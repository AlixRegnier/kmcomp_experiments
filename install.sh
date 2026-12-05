#!/bin/bash

source vars.sh
for script in ./scripts/install/*.sh; do
	bash $script
done
