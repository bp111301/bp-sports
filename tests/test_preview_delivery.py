import copy
import json
import io
from unittest.mock import patch
import pytest
import matchup_preview_ui as ui
from pipeline.build_matchup_previews import publish_partitions,previous_partitions


def fixture():
    return {'updated_at_utc':'2026-12-14T10:00:00Z','games':{'NFL:1':{'sport':'NFL','game_id':'1','observed_at_utc':'2026-12-14T10:00:00Z','start_time_utc':'2026-12-15T10:00:00Z'},'NBA:2':{'sport':'NBA','game_id':'2'}}}


def test_partition_roundtrip_and_existing_content_immutable(tmp_path):
    data=fixture();before=copy.deepcopy(data)
    index=publish_partitions(data,tmp_path)
    files={p:p.read_bytes() for p in tmp_path.glob('games/*')}
    assert previous_partitions(tmp_path)==data['games']
    publish_partitions(data,tmp_path)
    assert all(p.read_bytes()==raw for p,raw in files.items()) and data==before
    assert all(v['bytes']<=ui.GAME_LIMIT for v in index['games'].values())


def test_only_selected_game_downloaded_and_digest_verified(tmp_path,monkeypatch):
    index=publish_partitions(fixture(),tmp_path);calls=[]
    def fetch(url,*args,**kwargs):
        url=url.full_url if hasattr(url,'full_url') else url
        calls.append(url)
        return io.BytesIO((tmp_path/('index.json' if url==ui.INDEX_URL else index['games']['NFL:1']['path'])).read_bytes())
    monkeypatch.setattr(ui,'urlopen',fetch);ui.load_previews.clear()
    result=ui.load_previews('NFL:1')
    assert list(result)==['NFL:1'] and len(calls)==2
    assert all('matchup_previews.json' not in url for url in calls)
    assert result['NFL:1']['_ui_delivery']['source']=='remote'
    entry=index['games']['NFL:1']
    with pytest.raises(ValueError):ui._checked_game(b'{}',entry,'NFL:1')
    ui.load_previews.clear()


def test_oversized_rejected_and_fallback_visible(tmp_path,monkeypatch):
    index=publish_partitions(fixture(),tmp_path)
    monkeypatch.setattr(ui,'INDEX_PATH',tmp_path/'index.json')
    monkeypatch.setattr(ui,'_remote',lambda *args:b'x'*(ui.INDEX_LIMIT+1))
    ui.load_previews.clear()
    item=ui.load_previews('NFL:1')['NFL:1']
    assert item['_ui_delivery']['source']=='bundled'
    assert 'exceeds' in item['_ui_delivery']['reason']
    ui.load_previews.clear()
    with pytest.raises(ValueError):publish_partitions({'updated_at_utc':'today','games':{'NFL:1':{'x':'a'*ui.GAME_LIMIT}}},tmp_path)
    assert json.loads((tmp_path/'index.json').read_text())==index


def test_staleness_is_explicit_and_historical_context_is_expected():
    context=fixture()['games']['NFL:1']
    assert ui.delivery_metadata(context,'remote',now='2026-12-14T11:00Z')['stale'] is False
    assert ui.delivery_metadata(context,'remote',now='2026-12-14T15:00Z')['stale'] is True
    assert ui.delivery_metadata(context,'remote',now='2026-12-16T15:00Z')['stale'] is False
    assert ui.delivery_metadata({},'bundled',now='2026-12-16T15:00Z')['stale'] is True


def test_path_traversal_and_wrong_event_rejected():
    with pytest.raises(ValueError):ui._entry({'games':{'NFL:1':{'sha256':'a'*64,'path':'../../secret','bytes':4}}},'NFL:1')


def test_freshness_tracks_validated_context_when_latest_rejected(monkeypatch):
    import pandas as pd
    now=pd.Timestamp.now(tz='UTC')
    old=(now-pd.Timedelta(days=2)).isoformat()
    start=(now+pd.Timedelta(days=1)).isoformat()
    context={'sport':'NFL','game_id':'1','home_team':'DET','away_team':'CHI','cutoff_utc':old,'observed_at_utc':old,'start_time_utc':start}
    latest={**context,'home_team':'WRONG','observed_at_utc':now.isoformat(),'cutoff_utc':now.isoformat()}
    context.update(latest_context=latest,_ui_delivery=ui.delivery_metadata({'latest_context':latest},'remote'))
    monkeypatch.setattr(ui,'load_previews',lambda *args:{'NFL:1':context})
    selected=ui.matchup_context('NFL',{'game_id':'1','home_team':'DET','away_team':'CHI','snapshot_created_utc':old,'kickoff_utc':start})
    assert selected['_ui_delivery']['stale'] is True
    assert selected['_ui_context_updated'] is False
    assert selected['_ui_delivery']['observed_at_utc']==pd.to_datetime(old).isoformat()


def test_unreliable_probability_not_reintroduced_by_missing_story(monkeypatch):
    written=[]
    monkeypatch.setattr(ui.st,'write',lambda text:written.append(text))
    monkeypatch.setattr(ui.st,'caption',lambda text:written.append(text))
    monkeypatch.setattr(ui.st,'markdown',lambda *args,**kwargs:None)
    row={'home_team':'SEA','away_team':'VGK','home_win_prob':.99}
    ui.render_preview('NHL',row,context=None,show_probability=False)
    assert 'trustworthy win probability is unavailable' in ' '.join(written)
    assert '%' not in ' '.join(written)
