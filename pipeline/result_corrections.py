"""Append-only official observation corrections; never rewrites saved grading.

Score pairs use canonical team IDs, so a neutral-site home/away reversal cannot
silently attach a score to the wrong team. Only verified same-opponent finals
may be projected. The projection returns one result per event, not a new grade.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def _scores(value):
    if not isinstance(value, dict) or len(value) != 2:
        raise ValueError('Exactly two canonical team IDs required')
    output = {}
    for team, score in value.items():
        if not str(team) or isinstance(score, bool) or float(score) < 0 or not float(score).is_integer():
            raise ValueError('Invalid final score/team identity')
        output[str(team)] = int(score)
    return output


def official_observation(payload, sport, game_id, source_url):
    """Validate an ESPN summary header and retain its exact content digest."""
    if sport not in ('NBA', 'CBB'):
        raise ValueError('Unsupported correction sport')
    header = payload['header']
    competitions = header['competitions']
    if str(header['id']) != str(game_id) or len(competitions) != 1:
        raise ValueError('Official event identity conflict')
    competition = competitions[0]
    status = competition['status']['type']
    if status.get('name') != 'STATUS_FINAL' or status.get('completed') is not True:
        raise ValueError('Only confirmed final observations accepted')
    competitors = competition['competitors']
    if len(competitors) != 2:
        raise ValueError('Ambiguous official opponents')
    scores = _scores({str(c['team']['id']): c['score'] for c in competitors})
    expected = f'https://site.api.espn.com/apis/site/v2/sports/basketball/{"nba" if sport == "NBA" else "mens-college-basketball"}/summary?event={game_id}'
    if source_url != expected:
        raise ValueError('Unexpected authoritative source URL')
    return dict(sport=sport, game_id=str(game_id), scores=scores, source=source_url,
                source_sha256=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest())


def build_correction(original, official, reason, verified_at=None):
    before = _scores(original['scores']); after = _scores(official['scores'])
    if original['sport'] != official['sport'] or str(original['game_id']) != str(official['game_id']):
        raise ValueError('Saved event identity conflict')
    if not reason.strip() or not official.get('source') or not official.get('source_sha256'):
        raise ValueError('Correction requires source evidence and reason')
    if before == after:
        return None
    state = 'source_verified' if set(before) == set(after) else 'identity_review'
    event = dict(schema_version=1, sport=original['sport'], game_id=str(original['game_id']),
                 original_value=before, corrected_value=after, source=official['source'],
                 source_sha256=official['source_sha256'], reason=reason, review_status=state)
    event['correction_id'] = hashlib.sha256(json.dumps(event,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    event['verified_at_utc'] = verified_at or datetime.now(timezone.utc).isoformat()
    return event


def append_correction(path, event):
    if event is None:
        return False
    path = Path(path)
    existing = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    for row in existing:
        if row['correction_id'] == event['correction_id']:
            if {k:v for k,v in row.items() if k != 'verified_at_utc'} != {k:v for k,v in event.items() if k != 'verified_at_utc'}:
                raise ValueError('Conflicting correction identity')
            return False
    path.parent.mkdir(parents=True,exist_ok=True)
    # Workflow writers must be serialized by their branch concurrency group.
    with path.open('a') as stream:
        stream.write(json.dumps(event,sort_keys=True,allow_nan=False)+'\n')
    return True


def project_scores(original, corrections):
    """Derived official view, preserving the original record and grading cohort."""
    scores = _scores(original['scores'])
    applied = []
    for event in corrections:
        if event['sport'] != original['sport'] or str(event['game_id']) != str(original['game_id']):
            continue
        if event['review_status'] != 'source_verified' or set(event['corrected_value']) != set(scores):
            continue
        if event['original_value'] != scores:
            # A correction must extend the current verified observation chain.
            continue
        scores = _scores(event['corrected_value']); applied.append(event['correction_id'])
    return {**original, 'scores': scores, 'correction_ids': applied,
            'original_scores': dict(original['scores'])}
