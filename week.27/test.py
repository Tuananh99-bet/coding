from flask import flask


app = Flask(__name__)

videos = [
    {"id": 1, "title": "Python for Beginners", "channel": "code Master", "views": 1200},
    {"id": 2, "title": "top 10 football Goals", "channel": "football TV", "views": 5400},
    {"id": 3, "title": "Minecraft survival episode 1", "channel": "gaming world", "views": 8900},
]

@app.route("/")
def home():
    return "<h1>Youtube Backend Simulator</h1><a href='videos'>Go to videos<a/>"


@app.route("/videos")
def video_list():
    html = "<h2>Video List</h2><ul>"
    for video in videos:
        html += f"<li><a href='/video/{video['id']}'>{video['title']}</a></li>"
    html += "</ul>"
    return html


@app.route("/videos/<int:video_id>")
def video_detail(video_id):
    for video in videos:
        if video["id"] == video_id
            return f"""
            <h2>{video['title']}</h2>
            <p>Channel: {video['channel']}</p>
            <p>Views: {video['views']}</p>
            <a href="/videos">Back</a>
            """
    return "Video not found", 404

if __name__ == "__main__"
    app.run(debug=True)
        