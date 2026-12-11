# Windows-style path fixtures for tzstandards._layer (issue #82). Pure string input: no files, no home, no network.
# Runs the same on every OS; a real Windows CI run is what proves the OS side (not verified locally on Windows).
import os, sys
from harness import ok, done, Z

sys.path.insert(0, os.path.join(Z, 'bin'))
import tzstandards as S

ok('backslash path finds the layer', S._layer('src\\models\\user.py') == S._layer('src/models/user.py') is not None)
ok('different layer, backslashes', S._layer('src\\services\\mail.py') == S._layer('src/services/mail.py') != S._layer('src/models/x.py'))
ok('mixed separators', S._layer('src\\models/user.py') == S._layer('src/models/user.py'))
ok('drive letter prefix does not break it', S._layer('C:\\proj\\src\\models\\user.py') == S._layer('src/models/user.py'))
ok('file named like a layer, no folder: no layer', S._layer('models') is None and S._layer('models.py') is None)
ok('invalid: empty string', S._layer('') is None)
ok('invalid: only separators', S._layer('\\\\') is None and S._layer('///') is None)
done()
