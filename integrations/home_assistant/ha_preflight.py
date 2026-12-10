#!/usr/bin/env python3
"""LUMI HUB: Home Assistant preflight, READ-ONLY.

Uses only GET /api/ and GET /api/states; no state changes, login storage,
secrets on disk or network outside the configured Home Assistant host.
Python 3.10+ standard library.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

def require_url(text: str) -> str:
    parsed=urllib.parse.urlsplit(text)
    if parsed.scheme not in ("http","https") or not parsed.hostname:
        raise ValueError("HA_URL must be an http(s) URL with a host")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("HA_URL cannot contain credentials, query, or fragment")
    return text.rstrip("/")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never forward any bearer token to a redirect target."""
    def redirect_request(self,request,fp,code,msg,headers,newurl):
        raise urllib.error.HTTPError(request.full_url,code,"HTTP redirect blocked for HA token",headers,fp)

def check(url: str,token: str) -> dict:
    if not token.strip():
        raise ValueError("HA_TOKEN not configured")
    url=require_url(url)
    headers={"Authorization":"Bearer "+token.strip(),"Accept":"application/json","User-Agent":"LUMI-HA-MCP-Preflight/1.0"}
    result={"ha_url":urllib.parse.urlsplit(url).netloc,"reachable":False,
            "authenticated":False,"state_count":None,"recommendation":None}
    opener=urllib.request.build_opener(NoRedirect)
    for path in ("/api/","/api/states"):
        req=urllib.request.Request(url+path,headers=headers,method="GET")
        with opener.open(req,timeout=8) as response:
            data=json.load(response)
            if path=="/api/":
                if not isinstance(data,dict): raise ValueError("Unexpected /api/ response")
                result["reachable"]=True
                result["authenticated"]=True
            else:
                if not isinstance(data,list): raise ValueError("Unexpected /api/states response")
                result["state_count"]=len(data)
    result["recommendation"]="Install ha-mcp-for-xiaozhi in HACS; expose only selected entities to Assist."
    return result

def main() -> int:
    url=os.getenv("HA_URL","")
    token=os.getenv("HA_TOKEN","")
    if not url or not token:
        print("Configura HA_URL e HA_TOKEN como variaveis de ambiente. Nunca coloques tokens no GitHub.",file=sys.stderr)
        return 2
    try:
        # Never include the API token or a URL containing user-info in error output.
        result=check(url,token)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,urllib.error.URLError,TimeoutError) as e:
        print(json.dumps({"connected":False,"error_type":type(e).__name__,
                          "message":"Confirma o endereco, o token e a ligacao a rede local.",
                          "token_printed":False},ensure_ascii=False))
        return 1

if __name__=="__main__":
    raise SystemExit(main())
