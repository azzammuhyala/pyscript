# PyScript - Syntax Highlight - Nano for Linux

## How to install?
1. Download the `pyscript.nanorc` file in this repository folder.

2. Copy the `pyscript.nanorc` file to the nano highlight system folder:
```sh
cp pyscript.nanorc /usr/share/nano
# use `sudo cp pyscript.nanorc /usr/share/nano` if access is denied
```
Or you can include that file into a `.nanorc` file in the working directory:
```sh
nano .nanorc # edit the .nanorc file
```
Add this line in the `.nanorc` file:
```nano
include "./pyscript.nanorc"
```