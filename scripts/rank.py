"""Adapted from github-readme-stats src/calculateRank.js (MIT).
Copyright (c) 2020 Anurag Hazra. See THIRD_PARTY_LICENSES.md.
"""
def calculate_rank(data):
    keys=('commits','pull_requests','issues','reviews','stars','followers')
    if any(data.get(k) is None for k in keys):
        return None
    commits,prs,issues,reviews,stars,followers=(max(0,data[k]) for k in keys)
    def exp(x): return 1-2**(-x)
    def log(x): return x/(1+x)
    score=(2*exp(commits/1000)+3*exp(prs/50)+exp(issues/25)+exp(reviews/2)+4*log(stars/50)+log(followers/10))/12
    percentile=max(0,min(100,100*(1-score)))
    thresholds=(1,12.5,25,37.5,50,62.5,75,87.5,100)
    levels=('S','A+','A','A-','B+','B','B-','C+','C')
    return {'level':next(l for t,l in zip(thresholds,levels) if percentile<=t),'percentile':percentile}
