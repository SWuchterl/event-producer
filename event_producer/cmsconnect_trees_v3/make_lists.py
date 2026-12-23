#!/usr/bin/env python3
"""Write lists/{scout,offline}.txt, one job per line: sample files [cmsRun options].
The file separator is ';' because condor splits the line at ','.

Samples and options come from the job files of the v2 trees. Scouting files are grouped, 5 per job."""
import glob, os, re
here = os.path.dirname(os.path.abspath(__file__))
base = os.path.abspath(here + '/../../..')
V2 = {
    'scout': (base + '/hww-tagging/event_producer/cmsconnect_scouting_2024_ak15', 'jdl/train/*.jdl', 5),
    'offline': (base + '/Offline/CMSSW_10_6_30/src/DeepNTuples/hww-tagging/event_producer/cmsconnect_dnntuplev10_scoutingak15', 'jdl_train/*.jdl', 1),
}
os.makedirs(here + '/lists', exist_ok=True)
for kind, (d, pattern, n) in V2.items():
    out = []
    for jdl in sorted(glob.glob(d + '/' + pattern)):
        if jdl.endswith('_ul18.jdl'):  # not in the v2 submission
            continue
        t = open(jdl).read()
        get = lambda k: re.search(r'^%s *= *(.*?) *$' % k, t, re.M).group(1)
        src = re.search(r'^Queue .* from .*(samples/\S+)', t, re.M).group(1).replace('$(PROCABBR)', get('PROCABBR'))
        lines = open(d + '/' + src).read().split()
        opts = ' '.join(o for o in get('CMSRUNARGS').strip("'").split() if o.startswith('adhocFixMode'))
        jobs = [','.join(lines[i:i + n]).replace(',', ';') for i in range(0, len(lines), n)]
        assert sum(len(j.split(';')) for j in jobs) == sum(len(x.split(',')) for x in lines)
        out += [' '.join([get('PROCNAME'), j, opts]).strip() for j in jobs]
        print(kind, get('PROCNAME'), 'files', sum(len(j.split(';')) for j in jobs), 'jobs', len(jobs), opts)
    open(here + '/lists/%s.txt' % kind, 'w').write('\n'.join(out) + '\n')
    print(kind, 'total jobs', len(out))
