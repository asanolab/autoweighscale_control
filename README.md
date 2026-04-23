# Usage
```
roslaunch autoweighscale_control autoweighscale.launch
```
あとは、以下のような感じで外からpubすれば良い。
```
rostopic pub -1 /autoweighscale_operator/start_operation std_msgs/Bool "data: true"
```

# memo
## launch
- plc_ros_bridge_autoweighscale.launch
  - ros topic経由でplcに司令を送る
- autoweighscale.launch
  - bridge (上述)
  - operator (plcから出力されるtopicを直接pub/subするのではなく、ある程度操作しやすいようにまとめたラッパー)
    を同時に起動
## topic
- plcの生データは, /autoweighscale/xxx
- operatorでラッパーしたものは、/autoweighscale_operator/xxx

と分けている。基本的にはラッパーの方を使う想定。
