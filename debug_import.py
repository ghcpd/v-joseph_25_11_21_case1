import sys, os
print('cwd:', os.getcwd())
print('sys.path[0]:', sys.path[0])
print('listing files in cwd')
print(os.listdir('.'))
try:
    import app
    print('Imported app module:', app)
except Exception as e:
    print('Error importing app:', e)
