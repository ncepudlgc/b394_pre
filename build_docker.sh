#!/bin/bash
NAMESPACE="${1:-codebase_b394_app}"
docker build -t "$NAMESPACE" .
