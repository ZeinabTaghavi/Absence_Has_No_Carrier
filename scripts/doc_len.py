# prints the UTF-16 length of REPORT.md (minus trailing newline) and the tab endIndex after a full replace
import sys
t=open(sys.argv[1] if len(sys.argv)>1 else 'REPORT.md').read().rstrip('\n')
n=len(t.encode('utf-16-le'))//2
print('len16',n,'endIndex_after',n+2)
