from modules import create_app, start_background_tasks
from modules.socketio import socketio
from flask import Flask, render_template,request
app, config = create_app()

@app.route('/calculadora')
def calculadora():
    odd1 = request.args.get('odd1')
    odd2 = request.args.get('odd2')
    odd3 = request.args.get('odd3')

    return render_template("calculadora.html", odd1=odd1, odd2=odd2, odd3=odd3)

if __name__ == '__main__':
    start_background_tasks(app, config)
    socketio.run(app, host="0.0.0.0", port=8000, debug=True,use_reloader=False)
