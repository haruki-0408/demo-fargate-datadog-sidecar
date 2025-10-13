#!/bin/bash

# エンドポイントテスト用スクリプト
# 3つのエンドポイントをテストしてレスポンスを確認

ALB_URL="http://demo-fargate-datadog-alb-1712292004.ap-northeast-1.elb.amazonaws.com"

echo "=========================================="
echo "エンドポイントテストを開始します"
echo "=========================================="
echo ""

# 1. ヘルスチェックエンドポイント
echo "[1] ヘルスチェック: GET /"
echo "URL: ${ALB_URL}/"
RESPONSE=$(curl -s "${ALB_URL}/")
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "${ALB_URL}/")
echo "$RESPONSE" | jq .
echo "HTTP Status: ${STATUS}"
echo ""
echo "------------------------------------------"
echo ""

# 2. ユーザー一覧取得エンドポイント
echo "[2] ユーザー一覧取得: GET /api/v1/users"
echo "URL: ${ALB_URL}/api/v1/users"
RESPONSE=$(curl -s "${ALB_URL}/api/v1/users")
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "${ALB_URL}/api/v1/users")
echo "$RESPONSE" | jq .
echo "HTTP Status: ${STATUS}"
echo ""
echo "------------------------------------------"
echo ""

# 3. エラーエンドポイント
echo "[3] エラーテスト: GET /api/v1/error"
echo "URL: ${ALB_URL}/api/v1/error"
RESPONSE=$(curl -s "${ALB_URL}/api/v1/error")
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "${ALB_URL}/api/v1/error")
echo "$RESPONSE" | jq .
echo "HTTP Status: ${STATUS}"
echo ""
echo "------------------------------------------"
echo ""

echo "=========================================="
echo "全てのエンドポイントテスト完了"
echo "=========================================="
