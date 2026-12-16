// Build editable Figma layers from the bundled, self-contained Trail Atlas fixture.
figma.showUI(__html__, {width: 340, height: 186});
figma.ui.onmessage = async ({sample}) => {
  let frame;
  try {
    if (!sample || sample.name !== 'Trail Atlas' || !Array.isArray(sample.children) || sample.children.length !== 19)
      throw Error('Choose examples/trail-atlas/selection.json from this repository.');
    const fonts = await figma.listAvailableFontsAsync();
    const pick = bold => {
      const styles = bold ? ['Bold', 'Semi Bold'] : ['Regular'];
      for (const family of ['Arial','Inter','Roboto']) {
        const font = fonts.find(f => f.fontName.family === family && styles.includes(f.fontName.style));
        if (font) return font.fontName;
      }
      throw Error('Enable Arial, Inter, or Roboto (Regular and Bold), then retry.');
    };
    const regular = pick(false), bold = pick(true);
    await Promise.all([figma.loadFontAsync(regular),figma.loadFontAsync(bold)]);
    const box = sample.absoluteBoundingBox;
    frame = figma.createFrame(); frame.name = 'Trail Atlas'; frame.resize(box.width,box.height);
    frame.fills = sample.fills;
    frame.x = Math.round(figma.viewport.center.x-box.width/2); frame.y = Math.round(figma.viewport.center.y-box.height/2);
    for (const source of sample.children) {
      const b = source.absoluteBoundingBox;
      const n = source.type === 'TEXT' ? figma.createText() : figma.createRectangle();
      frame.appendChild(n);
      n.name=source.name;
      if(source.type==='TEXT'){
        n.fontName=source.style.fontWeight>=700?bold:regular;n.fontSize=source.style.fontSize;
        n.characters=source.characters;n.textAutoResize='NONE';
      }
      n.resize(b.width,b.height);n.x=b.x-box.x;n.y=b.y-box.y;
      if(source.pngBase64){
        const img=figma.createImage(figma.base64Decode(source.pngBase64));
        n.fills=[{type:'IMAGE',scaleMode:'FILL',imageHash:img.hash}];
      }else n.fills=source.fills;
      if(source.cornerRadius)n.cornerRadius=source.cornerRadius;
    }
    figma.currentPage.selection=[frame];figma.viewport.scrollAndZoomIntoView([frame]);
    figma.closePlugin('Trail Atlas frame created.');
  } catch(e) {
    if(frame)frame.remove();
    figma.ui.postMessage({error:String(e.message||e)});
  }
};
