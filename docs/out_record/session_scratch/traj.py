import sys,math
sys.path.insert(0,'.')
exec(open(sys.argv[1]).read().split("o=Oracle")[0].split("mode,fam")[0])
