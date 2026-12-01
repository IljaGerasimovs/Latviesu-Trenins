# -*- coding: utf-8 -*-
"""Точка входа для сборки .exe (PyInstaller): LatviesuTrenins.exe  |  LatviesuTrenins.exe --selfcheck=отчёт.txt  |  --screenshots=ПАПКА [--offscreen]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # встроенный Python с ._pth не добавляет папку скрипта сам


def main(argv):
    arg = next((a for a in argv[1:] if a.startswith('--selfcheck')), None)
    if arg is not None:
        import selfcheck
        path = arg.split('=', 1)[1] if '=' in arg else None
        if not path: return selfcheck.run()
        with open(path, 'w', encoding='utf-8') as f:
            return selfcheck.run(out=lambda s='': (f.write(str(s) + '\n'), f.flush()))
    arg = next((a for a in argv[1:] if a.startswith('--screenshots=')), None)
    if arg is not None:
        import shots
        return shots.run(arg.split('=', 1)[1], offscreen='--offscreen' in argv)
    import app
    return app.main()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
