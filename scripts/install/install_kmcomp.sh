#!/bin/bash

source vars.sh

mkdir -p kmcomp

# Extract repo name without .git
for BRANCH in v0.2 exp_bitpacking; do
  TARGET_DIR="$KMCOMP_DIR/KMCOMP_${BRANCH}"
  echo $TARGET_DIR
  git clone --branch "$BRANCH" --single-branch "$KMCOMP_GIT" "$TARGET_DIR"

  if [ "$BRANCH" = "v0.2" ]; then
    #Compile with metrics
    apptainer exec --bind $TARGET_DIR --pwd $TARGET_DIR container.sif bash -c 'mkdir build; cd build; cmake .. -DKMCOMP_BUILD_TYPE=Release -DKMCOMP_BUILD_MAIN=true -DKMCOMP_METRICS=true; make -j'
  else
    #Metrics are by default enabled in former versions of kmcomp (called bitmatrixshuffle)
    apptainer exec --bind $TARGET_DIR --pwd $TARGET_DIR container.sif ./build.sh

    #Homogeneous executable name among versions for former versions of kmcomp
    if [ -f $TARGET_DIR/build/main_bitmatrixshuffle ]; then
      ln -s $TARGET_DIR/build/main_bitmatrixshuffle $TARGET_DIR/build/kmcomp
    fi
  fi
done
