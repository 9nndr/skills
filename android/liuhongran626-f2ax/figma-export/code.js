// Shared with the connector. Read a single selection and only the fields needed for Android.
function selectedDesign(root, assets) {
  if (!root || root.type === "PAGE" || root.type === "DOCUMENT" || root.visible === false) {
    throw Error("请选择单个可见画框或组件。");
  }
  let seen = 0;
  function collect(node) {
    if (node.visible === false || node.opacity === 0) return null;
    if (++seen > 6000) throw Error("选区过大，请选择更小的画框。");
    const out = {id:node.id, type:node.type};
    const numeric = ["width","height","opacity","cornerRadius","strokeWeight","itemSpacing",
                     "paddingTop","paddingRight","paddingBottom","paddingLeft","layoutGrow","rotation"];
    const modes = ["layoutMode","layoutWrap","layoutPositioning","layoutAlign","layoutSizingHorizontal",
                   "layoutSizingVertical","primaryAxisSizingMode","counterAxisSizingMode",
                   "primaryAxisAlignItems","counterAxisAlignItems"];
    for (const key of numeric) if (typeof node[key] === "number" && node[key] !== 0) out[key] = node[key];
    for (const key of modes) if (typeof node[key] === "string" && node[key] !== "NONE") out[key] = node[key];
    const box = node.absoluteBoundingBox;
    if (box) out.absoluteBoundingBox = {x:box.x,y:box.y,width:box.width,height:box.height};
    else if (typeof node.x === "number" && typeof node.y === "number") {
      out.x = node.x; out.y = node.y;
    }
    for (const key of ["fills","strokes"]) {
      const paints = node[key];
      if (!Array.isArray(paints)) continue;
      const keep = paints.filter(p=>p.visible !== false && p.opacity !== 0).map(p=>{
        const desc = {type:p.type};
        if (p.type === "SOLID") {
          desc.color = {r:p.color.r,g:p.color.g,b:p.color.b};
          if (typeof p.opacity === "number") desc.opacity = p.opacity;
        }
        return desc;
      });
      if (keep.length) out[key] = keep;
    }
    if (Array.isArray(node.effects) && node.effects.some(e=>e.visible !== false)) out.effects = true;
    if (node.type === "TEXT") {
      out.characters = node.characters;
      out.style = {};
      if (typeof node.fontSize === "number") out.style.fontSize = node.fontSize;
      if (typeof node.fontWeight === "number") out.style.fontWeight = node.fontWeight;
      if (node.fontName && typeof node.fontName.family === "string") out.style.fontFamily = node.fontName.family;
      const lh = node.lineHeight;
      if (lh && typeof lh.value === "number" && (lh.unit === "PIXELS" || lh.unit === "PERCENT")) {
        out.style.lineHeightUnit = lh.unit === "PIXELS" ? "PIXELS" : "FONT_SIZE_%";
        if (lh.unit === "PIXELS") out.style.lineHeightPx = lh.value;
        else out.style.lineHeightPercentFontSize = lh.value;
      }
      if (typeof node.textAlignVertical === "string") out.style.textAlignVertical = node.textAlignVertical;
      if (typeof node.textAlignHorizontal === "string") out.style.textAlignHorizontal = node.textAlignHorizontal;
    } else if (typeof node.name === "string") out.name = node.name;
    const vector = ["VECTOR","BOOLEAN_OPERATION","STAR","POLYGON","LINE"].includes(node.type);
    if (!vector && "children" in node) {
      const items = node.children.map(collect).filter(Boolean);
      if (items.length) out.children = items;
    }
    const picture = (out.fills || []).some(p=>p.type === "IMAGE");
    if (assets && !out.children && (vector || (picture && node.type !== "TEXT"))) {
      assets.push({source:node, target:out});
    }
    return out;
  }
  const result = {document:collect(root)};
  if (!result.document) throw Error("没有可见节点。");
  return result;
}

// Desktop entry point
// Direct export uses framework views only. Project-aware resource generation runs in Codex.
function standalone(root) {
  let serial = 0;
  const notes = new Set();
  const dp = n => Number(n.toFixed(3)) + "dp";
  function rgb(node) {
    const p = (node.fills || []).slice().reverse().find(p=>p.type === "SOLID");
    if (!p) return null;
    const channels = [p.color.r,p.color.g,p.color.b];
    if (typeof p.opacity === "number" && p.opacity < 1) channels.unshift(p.opacity);
    return "#" + channels.map(x=>("0"+Math.round(x*255).toString(16)).slice(-2)).join("").toUpperCase();
  }
  function literal(value) {
    let v = value.replace(/\\/g,"\\\\").replace(/[\r\n\t]/g,x=>({"\r":"\\r","\n":"\\n","\t":"\\t"})[x])
      .replace(/["']/g,x=>"\\"+x).replace(/^[@?]/,x=>"\\"+x);
    if (v.trim() !== v || /  /.test(v)) v = '"' + v + '"';
    return v;
  }
  function escape(v) {
    return String(v).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g,"\uFFFD")
      .replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }
  function offset(child, parent) {
    const a = child.absoluteBoundingBox, b = parent.absoluteBoundingBox;
    if (a && b) return [a.x-b.x,a.y-b.y];
    if (typeof child.x === "number" && typeof child.y === "number") return [child.x,child.y];
    return null;
  }
  function element(node, parentMode, indent, placement) {
    const children = node.children || [];
    const flow = node.layoutMode;
    const auto = flow === "HORIZONTAL" || flow === "VERTICAL";
    const image = ["VECTOR","BOOLEAN_OPERATION","STAR","POLYGON","LINE","IMAGE"].includes(node.type)
       || (node.fills || []).some(p=>p.type === "IMAGE");
    const container = children.length > 0 || (node.type === "FRAME" && !image);
    const fixed = container && (!auto || node.layoutWrap === "WRAP" ||
      children.some(c=>c.layoutPositioning === "ABSOLUTE")) && children.length && children.every(c=>offset(c,node));
    const mode = !container ? null : fixed ? "FREE" : auto ? flow : "VERTICAL";
    const text = node.type === "TEXT";
    const tag = container ? (fixed ? "FrameLayout" : "LinearLayout") :
      text ? "TextView" : image ? "ImageView" : "View";
    const a = {id:"@+id/figma_view_" + (++serial)};
    for (const axis of ["Horizontal","Vertical"]) {
      const size = axis === "Horizontal" ? "width" : "height";
      const dim = (node.absoluteBoundingBox || node)[size];
      const sizing = node["layoutSizing" + axis];
      const mainAxis = parentMode === axis.toUpperCase();
      let value = "wrap_content";
      if (mainAxis && (sizing === "FILL" || node.layoutGrow === 1)) {
        value = "0dp"; a.layout_weight = "1";
      } else if (sizing === "FILL" || (node === root && container && size === "width" && sizing !== "HUG")) {
        value = "match_parent";
      } else if (sizing !== "HUG" && dim > 0 && (!text || sizing === "FIXED" || parentMode === "FREE")) {
        value = dp(dim);
      }
      a["layout_" + size] = value;
    }
    Object.assign(a, placement);
    const fill = rgb(node);
    if (fill) a[text ? "textColor" : "background"] = fill;
    if (node.opacity && node.opacity < 1) a.alpha = node.opacity;
    if (node.cornerRadius || node.strokes || node.type === "ELLIPSE") notes.add("圆角与描边需生成资源包");
    if (node.rotation || node.effects || (node.fills || []).some(p=>p.type.indexOf("GRADIENT") === 0))
      notes.add("特效需核对");
    if (image) notes.add("图片需导出资源包");
    if (fixed) notes.add("自由布局使用相对偏移");
    if (text) {
      a.text = literal(node.characters || "");
      const style = node.style || {};
      if (style.fontSize) a.textSize = Number(style.fontSize.toFixed(3)) + "sp";
      const lh = style.lineHeightUnit === "FONT_SIZE_%" ? style.fontSize * style.lineHeightPercentFontSize / 100 : style.lineHeightPx;
      if (Number.isFinite(lh) && lh > 0) a.lineHeight = Number(lh.toFixed(3)) + "sp";
      if (style.fontFamily) notes.add("字体需在目标工程中匹配，请导出 JSON 后生成资源包");
      if (style.textAlignVertical) a.includeFontPadding = "false";
      if (style.fontWeight >= 600) a.textStyle = "bold";
      if (style.textAlignHorizontal === "CENTER") a.gravity = "center_horizontal";
      if (style.textAlignHorizontal === "RIGHT") a.gravity = "end";
      const v = {TOP:"top",CENTER:"center_vertical",BOTTOM:"bottom"}[style.textAlignVertical];
      if (v) a.gravity = (a.gravity || "start") + "|" + v;
    }
    if (container && !fixed) {
      a.orientation = mode.toLowerCase();
      for (const pair of [["Left","Start"],["Right","End"],["Top","Top"],["Bottom","Bottom"]]) {
        const n = node["padding"+pair[0]];
        if (n) a["padding"+pair[1]] = dp(n);
      }
      const h = mode === "HORIZONTAL" ? node.primaryAxisAlignItems : node.counterAxisAlignItems;
      const v = mode === "VERTICAL" ? node.primaryAxisAlignItems : node.counterAxisAlignItems;
      const gravity = [{MIN:"start",CENTER:"center_horizontal",MAX:"end"}[h],
                       {MIN:"top",CENTER:"center_vertical",MAX:"bottom"}[v]].filter(Boolean);
      if (gravity.length) a.gravity = gravity.join("|");
    }
    let xml = indent + "<" + tag;
    if (node === root) xml += ' xmlns:android="http://schemas.android.com/apk/res/android"';
    Object.keys(a).forEach(k=>{xml += "\n" + indent + '    android:' + k + '="' + escape(a[k]) + '"';});
    if (!children.length) return xml + " />\n";
    xml += ">\n";
    const spaced = node.primaryAxisAlignItems === "SPACE_BETWEEN" && !children.some(c=>
      c.layoutGrow === 1 || c[mode === "HORIZONTAL" ? "layoutSizingHorizontal" : "layoutSizingVertical"] === "FILL");
    children.forEach((child, i)=>{
      const extra = {};
      if (fixed) {
        const point = offset(child,node);
        if (point[0]) extra.layout_marginStart = dp(point[0]);
        if (point[1]) extra.layout_marginTop = dp(point[1]);
      } else if (i && spaced) {
        xml += indent + '    <Space android:layout_width="0dp" android:layout_height="0dp" android:layout_weight="1" />\n';
      } else if (i && node.itemSpacing) {
        extra[mode === "HORIZONTAL" ? "layout_marginStart" : "layout_marginTop"] = dp(node.itemSpacing);
      }
      xml += element(child,mode,indent+"    ",extra);
    });
    return xml + indent + "</" + tag + ">\n";
  }
  const xml = '<?xml version="1.0" encoding="utf-8"?>\n' + element(root,null,"",{});
  return {xml, notes:Array.from(notes), count:serial};
}

const selected = figma.currentPage.selection;
if (selected.length !== 1) {
  figma.closePlugin("请先选中一个画框或组件。");
} else {
  try {
    const assets = [];
    const payload = selectedDesign(selected[0], assets);
    const output = standalone(payload.document);
    figma.showUI(__html__, {width:480, height:492, title:"F2AX · Figma to Android XML"});
    let busy = false, uiNonce = "";
    const initial = () => ({payload,xml:output.xml,notes:output.notes,count:output.count,assets:assets.length,uiNonce});
    figma.ui.onmessage = async function(message) {
      if (message.type === "ready" && typeof message.uiNonce === "string" && /^[0-9a-f]{32}$/.test(message.uiNonce)) {
        uiNonce = message.uiNonce;
        figma.ui.postMessage(initial());
        return;
      }
      if (message.type === "close") { figma.closePlugin(); return; }
      if (message.type !== "assets" || busy) return;
      busy = true;
      let total = 0;
      try {
        if (assets.length > 100) throw Error("图片超过 100 个，请缩小选区。");
        for (const item of assets) {
          const bytes = await item.source.exportAsync({format:"PNG",constraint:{type:"SCALE",value:1}});
          total += bytes.length;
          if (bytes.length > 8 * 1024 * 1024 || total > 24 * 1024 * 1024)
            throw Error("图片过大，请缩小选区。");
          item.target.pngBase64 = figma.base64Encode(bytes);
        }
        figma.ui.postMessage({payload, embedded:assets.length,uiNonce});
      } catch (error) {
        figma.ui.postMessage({uiNonce,error:"图片导出失败。请检查导出权限或缩小选区。"});
      } finally { busy = false; }
    };
    figma.ui.postMessage(initial());
  } catch (error) {
    figma.closePlugin(String(error.message));
  }
}
