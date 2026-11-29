from flask import Flask, redirect, render_template, url_for, request

app = Flask(__name__)

videos = [
    {"id": 1, "title": "Python for Beginners", "channel": "Code Master", "views": 1200, "likes": 10,},
    {"id": 2, "title": "Top 10 Football Goals", "channel": "Football TV", "views": 5400, "likes": 10,},
    {"id": 3, "title": "Minecraft Survival Episode 1", "channel": "Gaming World", "views": 8900, "likes": 10,},
    {"id": 4, "title": "Minecraft Survial Episode 2", "channel": "Gaming World", "views": 10000, "likes": 10,},
    {"id": 5, "title": "Minecraft Survival Episode 3", "channel": "Gaming World", "views": 15000, "likes": 10,}
]

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/videos")
def video_list():
    return render_template("videos.html", videos=videos)

# @app.route("/videos/<int:video_id>")
# def video_detail(video_id):
#     for video in videos:
#         if video["id"] == video_id:
#             video["views"] += 1
#             return render_template("video_detail.html", video=video)
#     return "Video not found", 404

# @app.route("/videos/<int:video_id>/dislike")
# def dislike_video(video_id):
#     for video in videos:
#         if video["id"] == video_id:
#             video["likes"] -= 1  
#             return redirect(url_for("video_detail", video_id=video_id))
#     return "Video not found", 404

@app.route("/videos/<int:video_id>", methods=["GET", "POST"])
def video_detail(video_id):
    for video in videos:
        if video["id"] == video_id:

            if request.method == "GET":
                video["views"] += 1


            if request.method == "POST":
                video["likes"] += 1 


            return render_template("video_detail.html", video=video)

    return "Video not found", 404



if __name__ == "__main__":
    app.run(debug=True)
