#!/usr/bin/env python3
"""Offline tests for the LUMI Home Assistant read-only preflight."""
import http.server
import json
import pathlib
import sys
import threading
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import ha_preflight

class FakeHA(http.server.BaseHTTPRequestHandler):
    calls=[]
    def do_GET(self):
        type(self).calls.append(("GET",self.path))
        if self.headers.get("Authorization")!="Bearer test-only":
            self.send_response(401)
            self.end_headers()
            return
        if self.path=="/api/":
            data={"message":"API running."}
        elif self.path=="/api/states":
            data=[{"entity_id":"light.test","state":"off"}]
        else:
            self.send_response(404)
            self.end_headers()
            return
        payload=json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
    def log_message(self,*a):
        pass

class TestHA(unittest.TestCase):
    def test_refuse_url_secrets(self):
        for addr in ("javascript:foo","http://bob:secret@localhost:8123",
                     "http://localhost:8123/?token=oops",""):
            with self.assertRaises(ValueError):
                ha_preflight.require_url(addr)
    def test_read_only(self):
        from http.server import ThreadingHTTPServer
        with ThreadingHTTPServer(("127.0.0.1",0),FakeHA) as server:
            server.timeout=.1
            th=threading.Thread(target=server.serve_forever,daemon=True)
            th.start()
            try:
                FakeHA.calls=[]
                result=ha_preflight.check("http://127.0.0.1:%s"%server.server_port,"test-only")
                self.assertEqual(result["state_count"],1)
                self.assertTrue(result["authenticated"])
                self.assertEqual(FakeHA.calls,[("GET","/api/"),("GET","/api/states")])
                self.assertNotIn("test-only",str(result))
            finally:
                server.shutdown()
                th.join(timeout=3)
    def test_redirect_is_blocked(self):
        req=__import__("urllib").request.Request("https://homeassistant.invalid/api/",headers={"Authorization":"Bearer test-only"})
        with self.assertRaises(__import__("urllib").error.HTTPError):
            ha_preflight.NoRedirect().redirect_request(req,None,302,"",{},"https://another.invalid/steal")

if __name__=="__main__":
    unittest.main()
