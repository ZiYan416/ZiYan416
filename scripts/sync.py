"""Sync public repository metrics and visible contributions. Never persist tokens."""
import os,json,urllib.request,datetime,collections,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=json.loads((ROOT/'config/profile.json').read_text());TOKEN=os.getenv('PROFILE_TOKEN') or os.getenv('GITHUB_TOKEN')
def api(path,payload=None):
    req=urllib.request.Request('https://api.github.com'+path,data=json.dumps(payload).encode() if payload else None,headers={'Authorization':'Bearer '+TOKEN,'Accept':'application/vnd.github+json','Content-Type':'application/json','User-Agent':'Lunar-Profile','X-GitHub-Api-Version':'2022-11-28'})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
def query(q,**v):
    d=api('/graphql',{'query':q,'variables':v})
    if d.get('errors') or not d.get('data',{}).get('user'):raise RuntimeError('GitHub GraphQL query failed')
    return d['data']['user']
def date_text(d):return d.strftime('%b ')+str(d.day)
def summary(days,today):
    active=sorted(d for d,n in days.items() if n>0);best=[];run=[]
    for d in active:
        run=run+[d] if run and (d-run[-1]).days==1 else [d]
        if len(run)>len(best):best=run[:]
    end=today if days.get(today,0)>0 else today-datetime.timedelta(days=1);cur=[]
    while days.get(end,0)>0:cur.insert(0,end);end-=datetime.timedelta(days=1)
    def period(seq):return date_text(seq[0])+' – '+date_text(seq[-1]) if len(seq)>1 else date_text(seq[0]) if seq else date_text(today)
    return {'total':sum(days.values()),'current':len(cur),'longest':len(best),'total_dates':(date_text(active[0])+', '+str(active[0].year)+' – Present') if active else None,'current_dates':period(cur),'longest_dates':period(best) if best else None}
def main():
    if not TOKEN:raise RuntimeError('Set GITHUB_TOKEN or PROFILE_TOKEN')
    login=P['username'];repos=[];page=1
    while True:
        batch=api(f'/users/{login}/repos?type=owner&per_page=100&page={page}');repos.extend(r for r in batch if not r['private'] and not r['fork']);page+=1
        if len(batch)<100:break
    langs=collections.Counter()
    for r in repos:langs.update(api('/repos/'+r['full_name']+'/languages'))
    meta=query('query($login:String!){user(login:$login){createdAt pullRequests{totalCount} issues{totalCount} followers{totalCount} repositoriesContributedTo(first:1,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount} contributionsCollection{totalPullRequestReviewContributions}}}',login=login)
    now=datetime.datetime.now(datetime.timezone.utc);today=now.date();created=datetime.date.fromisoformat(meta['createdAt'][:10]);days={};commits=0
    q='''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
    start=created
    while start<=today:
        end=min(datetime.date(start.year,12,31),today);a=datetime.datetime.combine(start,datetime.time.min,datetime.timezone.utc);b=min(datetime.datetime.combine(end,datetime.time(23,59,59),datetime.timezone.utc),now)
        coll=query(q,login=login,**{'from':a.isoformat(),'to':b.isoformat()})['contributionsCollection'];commits+=coll['totalCommitContributions']
        for w in coll['contributionCalendar']['weeks']:
            for item in w['contributionDays']:
                d=datetime.date.fromisoformat(item['date'])
                if start<=d<=end:days[d]=item['contributionCount']
        start=end+datetime.timedelta(days=1)
    rolling=query('''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}} commitContributionsByRepository(maxRepositories:100){repository{id}} pullRequestContributionsByRepository(maxRepositories:100){repository{id}} issueContributionsByRepository(maxRepositories:100){repository{id}} pullRequestReviewContributionsByRepository(maxRepositories:100){repository{id}}}}}''',login=login)['contributionsCollection']
    repo_sets=[rolling[k] for k in ['commitContributionsByRepository','pullRequestContributionsByRepository','issueContributionsByRepository','pullRequestReviewContributionsByRepository']];contributed=len({x['repository']['id'] for group in repo_sets for x in group}) if all(len(group)<100 for group in repo_sets) else None
    # Match the previous include_all_commits=true card's REST search where available.
    commit_source='GraphQL visible commit contributions'
    try:
        result=api('/search/commits?q=author:'+login+'&per_page=1')
        if result.get('incomplete_results'):raise RuntimeError('Incomplete commit search')
        commits=int(result['total_count']);commit_source='REST commit search (author)'
    except Exception as e:
        print('Commit search unavailable; using visible contribution count: '+type(e).__name__,file=sys.stderr)
    contributed=meta['repositoriesContributedTo']['totalCount']
    snap={'commit_source':commit_source,'followers':meta['followers']['totalCount'],'reviews':meta['contributionsCollection']['totalPullRequestReviewContributions'],'source':'GitHub REST + GraphQL (visible contributions)','captured':today.isoformat(),'public_repositories':len(repos),'stars':sum(r['stargazers_count'] for r in repos),'primary_languages':dict(collections.Counter(r['language'] for r in repos if r['language'])),'language_bytes':dict(langs),'calendar':rolling['contributionCalendar'],'commits':commits,'pull_requests':meta['pullRequests']['totalCount'],'issues':meta['issues']['totalCount'],'contributed_to':contributed,'streak_summary':summary(days,today)}
    target=ROOT/'data/snapshot.json';tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(snap,indent=2)+'\n');tmp.replace(target)
if __name__=='__main__':
    try:main()
    except Exception as e:print('GitHub sync failed; last good snapshot preserved: '+type(e).__name__,file=sys.stderr);sys.exit(1)
