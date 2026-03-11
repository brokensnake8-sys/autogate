#!/bin/bash
# test_client_api.sh — Test endpoint client.haloraga.com

MEMBER_ID="a83bafde-75ea-4550-b8bc-5fe29223cfc4"
AUTH="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjb2RlIjoiZjBmOTI2NzYtZGY0NS00NmVhLTkxYjYtYjE2OGJlOTdlZTVmIiwidXNlcm5hbWUiOiJ5YXNpbiIsImljb24iOiIxNzMxNjQyNDczNzYxLUZyYW1lIDEuanBnIiwibGlzdE1vZHVsZUFjY2VzcyI6W3sibW9kdWxlSWQiOiIxZGU4OTFkYy02NjFiLTExZWYtYTRiNC1iZGE5MTU2ZmViNTAiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiMDVlZDlhYjgtNWFkNy0xMWVmLWI2Y2QtNGNiNGE1MWM5Y2JiIiwiY2FuUmVhZCI6MSwiY2FuQ3JlYXRlIjoxLCJjYW5VcGRhdGUiOjEsImNhbkRlbGV0ZSI6MX0seyJtb2R1bGVJZCI6IjBkMzNlZTYyLTY4ZDgtMTFlZi04ZGI1LTBkY2RlMGZiNDY2ZiIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiIxZjdlMzExMi02YjkwLTExZWYtYjcwMC03MjhkNmM3NzBmZTYiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiN2Y1YTI1NzItNzk3ZS0xMWVmLTg0OGUtMDU2NGU5NjMzMmQxIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6IjQyODYwYTJlLTA0YjItMTFmMS05N2UxLTRmMTg4Yzc3YWYwNyIsImNhblJlYWQiOjEsImNhbkNyZWF0ZSI6MSwiY2FuVXBkYXRlIjoxLCJjYW5EZWxldGUiOjF9LHsibW9kdWxlSWQiOiIwNWVkODllMi01YWQ3LTExZWYtYjZjZC00Y2I0YTUxYzljYmIiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiMDVlZDhhODItNWFkNy0xMWVmLWI2Y2QtNGNiNGE1MWM5Y2JiIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6IjA1ZWQ4YjJjLTVhZDctMTFlZi1iNmNkLTRjYjRhNTFjOWNiYiIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiIwNWVkOWJmOC01YWQ3LTExZWYtYjZjZC00Y2I0YTUxYzljYmIiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiZDcxNTkyY2MtNzA0ZC0xMWVmLWJjMjUtM2FiMmNmZjY2NDEwIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6IjJhNDkzZjIwLTgyMDAtMTFlZi1iNzcwLWJlYmQ3YjJmN2JkOSIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiIxYmJkNzBhYy1iNmY4LTExZWYtOTBmZC05YzRkYWY4Nzk1NTQiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiMDQ4Y2E4ZjAtMTM2Mi0xMWYwLWI4OGUtZTA0NmJiZDcwNDhkIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6ImEyODljNGNlLTE1ZDQtMTFmMC04NTYyLTM0OWU3ZTlkOWEyOSIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiJlMzFiMDAyOC04MTJmLTExZWYtYTFkMS00YTE4OWFiYmRjMWYiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiZTMxYjE2ZWUtODEyZi0xMWVmLWExZDEtNGExODlhYmJkYzFmIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6IjE4YmIxZDQ2LTgyMDAtMTFlZi1iNzcwLWJlYmQ3YjJmN2JkOSIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiJmMGJlNTVmZi0xZjcxLTQ2MTQtOGNhNS0wYTIyODQ0N2Y3ODIiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiZGUzMmE3OTgtZDVhNi0xMWVmLWEzYmUtZWI1ZTE1NGQ0MzZiIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6ImRlMzNmNGE0LWQ1YTYtMTFlZi1hM2JlLWViNWUxNTRkNDM2YiIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9LHsibW9kdWxlSWQiOiJkZTMzZjkxOC1kNWE2LTExZWYtYTNiZS1lYjVlMTU0ZDQzNmIiLCJjYW5SZWFkIjowLCJjYW5DcmVhdGUiOjAsImNhblVwZGF0ZSI6MCwiY2FuRGVsZXRlIjowfSx7Im1vZHVsZUlkIjoiMDQ4Y2M2NjQtMTM2Mi0xMWYwLWI4OGUtZTA0NmJiZDcwNDhkIiwiY2FuUmVhZCI6MCwiY2FuQ3JlYXRlIjowLCJjYW5VcGRhdGUiOjAsImNhbkRlbGV0ZSI6MH0seyJtb2R1bGVJZCI6ImEyOGFjZDg4LTE1ZDQtMTFmMC04NTYyLTM0OWU3ZTlkOWEyOSIsImNhblJlYWQiOjAsImNhbkNyZWF0ZSI6MCwiY2FuVXBkYXRlIjowLCJjYW5EZWxldGUiOjB9XSwiaWF0IjoxNzcyMDk1Njc1LCJleHAiOjE3NzIxODIwNzV9.HedQmjmILxTHZqSKgco_2Mn8T6hpVPYr06Nb7lysZeM"

CLIENT="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImYwZjkyNjc2LWRmNDUtNDZlYS05MWI2LWIxNjhiZTk3ZWU1ZiIsImMiOiJhZWIxYjUzZS01NzI5LTQ0ZTYtOWZkOS1iNzI2MzQ0ZjFkOGUiLCJuYW1lIjoieWFzaW4iLCJ1c2VybmFtZSI6Inlhc2luIiwiaWF0IjoxNzcyMDk1Njc1LCJleHAiOjE3NzIxODIwNzV9.xI7T4JVLVUjJ6qHYOIwYz_DAeE56OQITqrADk0cnlOo"

BASE="https://client.haloraga.com/api/v1"

echo "======================================"
echo "1. GET member fingerprint data"
echo "======================================"
curl -s -X GET "$BASE/member-fingerprints/$MEMBER_ID" \
  -H "Authorization: Bearer $AUTH" \
  -H "client: $CLIENT" \
  -H "Accept: application/json" | python3 -m json.tool 2>/dev/null || echo "Response tidak valid JSON"

echo ""
echo "======================================"
echo "2. GET semua fingerprints member"
echo "======================================"
curl -s -X GET "$BASE/member-fingerprints?member=$MEMBER_ID" \
  -H "Authorization: Bearer $AUTH" \
  -H "client: $CLIENT" \
  -H "Accept: application/json" | python3 -m json.tool 2>/dev/null || echo "Response tidak valid JSON"

echo ""
echo "======================================"
echo "3. Test POST enroll dengan finger dari capture"
echo "======================================"
if [ -f "debug_last_template.txt" ]; then
    FINGER=$(cat debug_last_template.txt)
    echo "Mengirim template (${#FINGER} chars) ke POST $BASE/member-fingerprints/$MEMBER_ID"
    curl -s -X POST "$BASE/member-fingerprints/$MEMBER_ID" \
      -H "Authorization: Bearer $AUTH" \
      -H "client: $CLIENT" \
      -H "Content-Type: application/json" \
      -H "Accept: application/json" \
      -d "{\"finger\": \"$FINGER\"}" | python3 -m json.tool 2>/dev/null || echo "Response tidak valid JSON"
else
    echo "debug_last_template.txt tidak ada — jalankan main.py dulu"
fi
