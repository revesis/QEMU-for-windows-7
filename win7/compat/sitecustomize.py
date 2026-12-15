import shutil
if hasattr(shutil._winapi, 'CopyFile2'):
    del shutil._winapi.CopyFile2
