#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os, json, requests
from flask import Flask, request, jsonify

app = Flask(__name__)
QYWX_API_URL = os.environ.get('QYWX_API_URL', 'http://127.0.0.1:5005/wechat')
QYWX_SECRET_KEY = os.environ.get('QYWX_SECRET_KEY', '')
QYWX_TOUSER = os.environ.get('QYWX_TOUSER', '@all')
BRIDGE_KEY = os.environ.get('BRIDGE_KEY', '')

def log(msg):
    print(f"[wx_bridge] {msg}", flush=True)

@app.route('/cgi-bin/webhook/send', methods=['GET','POST','HEAD','OPTIONS'])
def webhook_send():
    log(f"=== {request.method} {request.url} ===")
    req_key = request.args.get('key', '')
    if request.method in ('HEAD','OPTIONS'):
        return jsonify({"errcode":0,"errmsg":"ok"})
    if request.method == 'GET':
        return jsonify({"errcode":0,"errmsg":"ok"})
    if not BRIDGE_KEY or req_key != BRIDGE_KEY:
        log(f"key错误: {req_key}")
        return jsonify({"errcode":90001,"errmsg":"invalid webhook key"}), 403
    try:
        data = request.get_json(force=True)
        log(f"Body: {json.dumps(data,ensure_ascii=False)[:200]}")
    except Exception as e:
        log(f"JSON解析失败: {e}")
        return jsonify({"errcode":90001,"errmsg":"invalid json"}), 400
    msgtype = data.get('msgtype','text')
    if msgtype == 'text':
        content = data.get('text',{}).get('content','')
    elif msgtype == 'markdown':
        content = data.get('markdown',{}).get('content','')
    elif msgtype == 'image':
        content = '[图片]'
    elif msgtype == 'news':
        arts = data.get('news',{}).get('articles',[])
        content = '\n'.join([f"- {a.get('title','')}" for a in arts]) if arts else ''
    else:
        content = f'[{msgtype}]'
    if not content:
        return jsonify({"errcode":90001,"errmsg":"empty content"}), 400
    payload = {"msgtype":"1","key":QYWX_SECRET_KEY,"num":"1","touser":QYWX_TOUSER,"title":"飞牛通知","content":content}
    try:
        resp = requests.post(QYWX_API_URL, json=payload, timeout=10)
        result = resp.json()
        log(f"qywx_api: {result.get('status')}")
        if result.get('status') == 'sucessed':
            return jsonify({"errcode":0,"errmsg":"ok"})
        return jsonify({"errcode":50001,"errmsg":str(result)}), 500
    except Exception as e:
        log(f"异常: {e}")
        return jsonify({"errcode":50002,"errmsg":str(e)}), 500

@app.route('/', methods=['GET'])
def root():
    return jsonify({"service":"飞牛企微自建应用桥接器","docker":"true","key":BRIDGE_KEY,"port":5006})

if __name__ == '__main__':
    print("wx_bridge Docker版启动 0.0.0.0:5006", flush=True)
    app.run('0.0.0.0', 5006, debug=False)
