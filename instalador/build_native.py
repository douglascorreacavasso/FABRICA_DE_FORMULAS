"""Build in CI, not on a beta tester's machine."""
import argparse, platform, shutil, sys, tempfile
from pathlib import Path
from recovery import build, choose, smoke, ui_smoke
from pack_posix import pack
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'release');a=p.parse_args()
    system=platform.system(); arch=platform.machine(); req={'Linux':'requirements-linux.txt','Darwin':'requirements-macos.txt'}[system]
    name={'Linux':'FabricaDeFormulas-Linux-x64.sh','Darwin':'FabricaDeFormulas-macOS-'+('arm64' if arch=='arm64' else 'x64')+'.command'}[system]
    with tempfile.TemporaryDirectory(prefix='ff-native-') as t:
        bundle,rel=choose(('normal','clean-cache'),lambda profile:build(profile,Path(t),req,system))
        pack(bundle,a.output/name,system,arch)
