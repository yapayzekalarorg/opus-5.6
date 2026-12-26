import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = ['render_shot.py'] + sys.argv[sys.argv.index('--') + 1:]
exec(compile(open(os.path.join(sys.path[0], 'render_shot.py'), encoding='utf8').read(), 'render_shot.py', 'exec'))
