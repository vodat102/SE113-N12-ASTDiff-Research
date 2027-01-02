"""Run the original JDK visitor on the exact same files. JDK 21 single-source mode."""
from pathlib import Path
import subprocess,tempfile,sys
root=Path(__file__).resolve().parent
def batch(pairs):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)
  (p/'JdkBatch.java').write_text((root/'JdkBatch.java').read_text()+'\n'+'\nclass ChangeSlice'+(root/'ChangeSlice.java').read_text().split('public class ChangeSlice',1)[1],encoding='utf8')
  (p/'pairs.lst').write_text('\n'.join(str(x.resolve()) for x in pairs),encoding='utf8')
  return subprocess.check_output(['java','-Dfile.encoding=UTF-8',str(p/'JdkBatch.java'),str(p/'pairs.lst')],encoding='utf8',timeout=120)
if __name__=='__main__':print(batch(sorted(Path(sys.argv[1]).glob('J*'))))
