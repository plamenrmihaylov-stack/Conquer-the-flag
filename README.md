# Conquer-the-flag
Performance Engineering

The HDR, FFC, and t-digest agent workspaces are included as Git submodules.
Clone with `git clone --recurse-submodules`, or initialize them in an existing
clone with `git submodule update --init --recursive`.

On Windows, long paths may be needed when checking out the workspaces. Enable
Git's `core.longpaths` setting before initializing the submodules if checkout
fails because a filename is too long.
