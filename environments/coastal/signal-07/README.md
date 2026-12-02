北岬 07 · NORTH REACH / SIGNAL 07
Blender 4.3.2 | 可编辑环境场景 | 单位：米

打开 Signal_07.blend，按小键盘 0 进入相机视图，F12 可重渲染。
CAM 01 是主图，CAM 02 为建筑近景，CAM 03 为背面检查。塔身、岸礁、栈桥、设备、布景均按集合分开；材质为程序化节点，无外部贴图依赖。
底座 15.6 × 12.4 m，海面以上到天线顶约 10.3 m。主模型按展示镜头制作，不是游戏低模。
工程已在独立 Blender 进程重新打开；场景中有 742 个对象（含曲线、灯光、摄像机），网格应用修改器后约 15.5 万三角面（未计曲线，含海面和布景）。
已扫描网格的零面积面，没有发现。未做全场景非流形、互穿、UV、烘焙或游戏引擎验收。

生成脚本：build_station.py。正片与技术预览：
  blender -b -t 9 --factory-startup --python-exit-code 1 --python build_station.py -- . final
  blender -b --factory-startup --python-exit-code 1 --python build_station.py -- . rear
  blender -b --factory-startup --python-exit-code 1 --python build_station.py -- . neutral
SIGNAL_SEED 环境变量可改变岩石、泡沫和杂草的次要变化，默认 37。
本机没有可用 Blender MCP 或 GPU 后端；使用 Blender CLI 与 Cycles CPU 渲染。本机构建不支持 OpenImageDenoise。
