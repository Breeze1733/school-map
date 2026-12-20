from pathlib import Path
import json, base64

web = Path("web")


def text(name):
    return (web / name).read_text(encoding="utf-8-sig")


def encode(raw):
    return base64.b64encode(raw).decode("ascii")


def js(code):
    return "data:text/javascript;base64," + encode(code.encode())


lib = {
    "three-core": js(text("vendor/three.core.min.js")),
    "three": js(text("vendor/three.module.js").replace("./three.core.min.js", "three-core")),
}
data = {
    name: encode((web / name).read_bytes())
    for name in ["ground.png", "land.webp", "horizon.webp", "campus.gz", "region.gz"]
}
page = text("index.html").replace('{"three":"./vendor/three.module.js"}', json.dumps(lib))
page = page.replace(
    "/* data */",
    "window.PLACES=" + text("places.json").replace("<", "\\u003c") + ";window.DATA=" + json.dumps(data),
)
page = page.replace('src="./app.js">', ">" + text("app.js"))
Path("华工大学城3D地图.html").write_text(page, encoding="utf8")
