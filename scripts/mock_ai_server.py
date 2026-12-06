#!/usr/bin/env python3
"""Servidor mock compatible con OpenAI (/chat/completions, SSE y JSON)
para probar la integración de IA de la copia local sin gastar API real."""
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Methods', '*')

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        try:
            body = json.loads(self.rfile.read(n) or b'{}')
        except Exception:
            self.send_error(400); return
        if ':generateContent' in self.path:
            if not self.headers.get('x-goog-api-key'):
                data = json.dumps({'error': {'code': 401, 'message': 'API key inválida',
                                             'status': 'UNAUTHENTICATED'}}).encode()
                self.send_response(401)
            else:
                blob = json.dumps(body, ensure_ascii=False)
                if 'Responde exactamente' in blob:
                    txt = 'OK'
                else:
                    txt = ('Localicé **2 artículos** pertinentes sobre tu consulta. '
                           'El artículo 15 establece los requisitos para ser alcalde municipal '
                           '[Art. 15]. Consulta también el artículo 18 sobre pérdida de la credencial [Art. 18].')
                resp = {'candidates': [{'content': {'role': 'model', 'parts': [{'text': txt}]},
                                        'finishReason': 'STOP'}]}
                data = json.dumps(resp, ensure_ascii=False).encode()
                self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self._cors()
            self.end_headers()
            self.wfile.write(data)
            return
        if not self.path.endswith('/chat/completions'):
            self.send_error(404); return
        auth = self.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            data = json.dumps({'error': {'message': 'Missing API key'}}).encode()
            self.send_response(401)
        elif body.get('stream'):
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self._cors()
            self.end_headers()
            partes = ['Localicé ', '**2 artículos**', ' pertinentes sobre tu consulta. ',
                      'El artículo 15 establece los requisitos para ser alcalde municipal ',
                      '[Art. 15]. Consulta también el artículo 18 sobre pérdida de la credencial [Art. 18].']
            for p in partes:
                ev = {'choices': [{'delta': {'content': p}}]}
                self.wfile.write(('data: ' + json.dumps(ev, ensure_ascii=False) + '\n\n').encode())
                self.wfile.flush()
                time.sleep(0.12)
            self.wfile.write(b'data: [DONE]\n\n')
            return
        else:
            resp = {'choices': [{'message': {'role': 'assistant', 'content': 'OK'}}]}
            data = json.dumps(resp, ensure_ascii=False).encode()
            self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

HTTPServer(('127.0.0.1', 8787), H).serve_forever()
