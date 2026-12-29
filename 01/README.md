# 01 · 分流器与采样电路板协同冷却装置

**机密 · V6.0 整体爆炸图版 · 技术交底初稿**

采样板经开窗绝缘膜紧贴分流器。冷板从另一侧带走合金带及两端接合区的热量，绕边导热件将板上发热器件连接到冷板侧缘。名义接触面为 84 mm × 36 mm，采用 R134a 直冷支路。

## 交底书与附图

- [Word 源文件](exploded_v6/output/分流器协同冷却_技术交底书_V6.0_整体爆炸图版.docx) · [PDF 阅读版](exploded_v6/output/分流器协同冷却_技术交底书_V6.0_整体爆炸图版.pdf)。第 3 页的图 1 为整体爆炸图，图 1-1 为合拢后的三视图。
- [图号与剖面对应关系](exploded_v6/output/附图阅读说明.txt) · [图纸总览](exploded_v6/output/PNG/Overview.png) · [CAD 总图](exploded_v6/output/DWG/Overview.dwg)
- [DWG](exploded_v6/output/DWG/) · [DXF](exploded_v6/output/DXF/) · [SVG](exploded_v6/output/SVG/) · [PNG](exploded_v6/output/PNG/)

## 三维装配

![分流器、PCB、绕边导热件与冷板](model_3d/output/Assembly.png)

下载 [交互式模型](model_3d/output/ShuntCooling.html) 后用浏览器打开，可离线旋转、分解和查看剖面。另存有 [STEP 装配](model_3d/output/ShuntCooling.step)、[GLB 模型](model_3d/output/ShuntCooling.glb)、[纵剖图](model_3d/output/Section-AA.png)、[横剖图](model_3d/output/Section-BB.png) 和 [模型说明](model_3d/output/说明.txt)。

图 1 与模型采用下装式节流片，图 7 为上装变形方案。装置用于说明结构关系，尚未进行仿真或制造验证。

## 设计记录与源文件

[项目术语](CONTEXT.md) · [设计讨论](docs/专利点子收集.md) · [分流器结构与发热调研](docs/车用分流器结构与发热调研.md)。历史选项与当前方案有差异时以本版交底书为准。外部论文参见 [van Erp 等](https://doi.org/10.1038/s41586-020-2666-1) 和 [Wu 等](https://doi.org/10.1038/s41928-025-01449-4)。

- `model_3d/` 保存三维建模、几何检查与浏览器预览源码。使用 Python 3.12、NumPy 和 cadquery-ocp-novtk 7.9.3.1.1。按顺序运行 build.py、section.py、longsection.py、pack.py 可重新生成模型和预览。Three.js 0.160.1 与许可证随附。
- `exploded_v6/work/` 保存图纸与交底书生成脚本，工作目录为 `exploded_v6/`。图纸生成依次使用 project.py、fig.py、all.py，彩色图使用 color.cjs，Word 使用 build.py。脚本会覆盖同名输出，运行前先保存手工修改。
- 重建 Word 依赖本机原模板 `01/restored.docx`，脚本按原始散列校验。模板样例不随仓库发布，现有 Word 可直接编辑。CAD 和 Word 导出依赖本地 AutoCAD、Word，部分脚本还使用 Pillow、python-docx、pypdfium2、Node.js、Playwright 和 Chrome。
