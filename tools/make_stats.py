#!/usr/bin/env python3
"""Build stats.json for b6studios.com from two Statusbrew get_report_insights results.

Usage: python3 tools/make_stats.py lifetime.json engagement.json
  lifetime.json   = channel_followers, channel_views_SUM, channel_video_views_SUM by dataSources,
                    from 2025-06-01T00:00:00 to the end of yesterday (America/Los_Angeles)
  engagement.json = channel_engagement_SUM, channel_reach_SUM by dataSources, the last 60 full days
Writes stats.json only if every number passes the sanity checks; otherwise exits non-zero.
"""
import json, sys, datetime, os

SHOWS = {
  'forever-zone': {
    'Instagram': 'ig:page:17841478195498545',
    'TikTok':    'tt:_000gGZwNFVRSMIdv9JqSnFZt3vxBpgSFveL',
    'Facebook':  'fb:page:1084002041462069',
    'YouTube':   'youtube:UCdeKM-ReeZf-GbarLNwpQiQ',
    'Threads':   'threads:28033213502947243',
  },
  'life-100': {
    'Instagram': 'ig:page:17841478028444154',
    'TikTok':    'tt:_000enzXhf48l6DiIcQZBca_9YHCwQIUOhOr',
    'Facebook':  'fb:page:1109210862285694',
    'YouTube':   'youtube:UCdf7S50PbXYN5TZhkZ3ILsA',
    'Threads':   'threads:27385660504434624',
  },
}

def rows(path):
    d = json.load(open(path))
    return {r['dimensions']['dataSources']: r['values'] for r in d['data']}

life, eng = rows(sys.argv[1]), rows(sys.argv[2])
prev = json.load(open('stats.json')) if os.path.exists('stats.json') else None
out = {'shows': {}}
for show, src in SHOWS.items():
    plat = []
    for name, ds in src.items():
        v = life.get(ds)
        if v is None: sys.exit(f'missing data source {ds} ({show} {name})')
        views = v.get('channel_video_views_SUM', 0) if name == 'TikTok' else v.get('channel_views_SUM', 0)
        fol = None if name == 'Facebook' else int(v.get('channel_followers') or 0)
        plat.append([name, fol, int(views or 0)])
    plat.sort(key=lambda p: -p[2])
    followers = sum(p[1] or 0 for p in plat)
    views = sum(p[2] for p in plat)
    ig = eng.get(src['Instagram']) or {}
    reach = ig.get('channel_reach_SUM') or 0
    if reach <= 0: sys.exit(f'{show}: no Instagram reach in engagement window')
    er = round(ig.get('channel_engagement_SUM', 0) / reach * 100, 1)
    if not (1 <= er <= 80): sys.exit(f'{show}: engagement rate {er}% looks wrong')
    if prev and show in prev.get('shows', {}):
        p = prev['shows'][show]
        for k, n in (('followers', followers), ('views', views)):
            if n < p[k] * 0.8: sys.exit(f'{show}: {k} fell from {p[k]} to {n}; refusing to publish')
    out['shows'][show] = {'followers': followers, 'views': views, 'er': f'{er}%', 'plat': plat}

today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-8))).date()
out['asof'] = today.strftime('%b ') + str(today.day) + today.strftime(', %Y')
out['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(out, open('stats.json', 'w'), indent=1)
print(json.dumps(out['shows'], indent=1))
