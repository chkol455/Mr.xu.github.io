from flask import Flask, render_template
from werkzeug.serving import make_server
import threading

app = Flask(__name__)
# 允许模板在修改后自动重新加载（便于开发时立即查看更改）
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.jinja_env.auto_reload = True

# 路由：访问根路径时渲染 index.html
@app.route('/')
@app.route('/index.html')
def index():
    return render_template('index.html')


# 路由：渲染 zhuye.html（支持两种路径，方便直接访问与链接兼容）
@app.route('/zhuye')
@app.route('/zhuye.html')
def zhuye():
    return render_template('zhuye.html')


class ServerThread(threading.Thread):
    """在单独线程中运行 WSGI server，这样主线程可以监听 stdin 来控制停止。"""
    def __init__(self, app, host='127.0.0.1', port=5000):
        threading.Thread.__init__(self)
        self.server = make_server(host, port, app)
        self.ctx = app.app_context()
        self.ctx.push()

    def run(self):
        print('Starting server on http://127.0.0.1:5000')
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


if __name__ == '__main__':
    # 注意：不要使用 Flask 自带的 reloader（debug 的 reloader 会创建子进程，导致 stdin 控制复杂化）
    server = ServerThread(app)
    server.start()

    try:
        while True:
            cmd = input("输入 '1' 并回车以停止服务器：").strip()
            if cmd == '1':
                print('正在停止服务器...')
                server.shutdown()
                server.join()
                print('服务器已停止。')
                break
    except (KeyboardInterrupt, EOFError):
        # 当用户按 Ctrl+C 或终端关闭时也优雅停机
        print('\n检测到中断，正在停止服务器...')
        server.shutdown()
        server.join()
        print('服务器已停止。')