#!/bin/bash
# Запуск локального сервера (unix)
uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000} --reload
