import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hook
info = hook.build_scene(); json.dump(info["steps"], open(sys.argv[1], "w")); print(info["steps"])
