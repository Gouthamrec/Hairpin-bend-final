from flask import Flask,request,jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

traffic_data = {}

@app.route('/update',methods=['POST'])
def update():

    global traffic_data

    traffic_data = request.json

    print("AI DATA:",traffic_data)

    return jsonify({"status":"ok"})


@app.route('/traffic',methods=['GET'])
def traffic():

    return jsonify(traffic_data)


if __name__ == "__main__":

    app.run(host="0.0.0.0",port=5000)