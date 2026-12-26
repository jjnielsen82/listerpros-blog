"""Speed pass for blog pages (12-25). Same photos, same places: they come from our own address instead of an outside server, say how big they
are so the text does not jump, and the first one is asked for first. The small copies in images/w are made by make_photo_sizes.py."""
CDN='https://cdn.jsdelivr.net/gh/jjnielsen82/listerpros-blog@main/images/'
FONT='/assets/lp/option-a-20260911/inter-latin-var.woff2'
def size(path):
    b=path.read_bytes();i=2
    while i<len(b)-9 and b[i]==0xFF:
        if 0xC0<=b[i+1]<=0xCF and b[i+1] not in(0xC4,0xC8,0xCC):return int.from_bytes(b[i+7:i+9],'big'),int.from_bytes(b[i+5:i+7],'big')
        i+=2+int.from_bytes(b[i+2:i+4],'big')
def quicken_blog(s,root):
    for el in s.select('link[href*="fonts.googleapis.com"],link[href*="fonts.gstatic.com"]'):el.decompose()
    link=s.new_tag('link',rel='preload',href=FONT);link['as']='font';link['type']='font/woff2';link['crossorigin']='';s.head.append(link)
    first=True
    for img in s.select('main img[src],article img[src]'):
        src=img['src']
        if not src.startswith(CDN):continue
        name=src[len(CDN):];file=root/'images'/name;dim=size(file) if file.exists() and name.lower().endswith('.jpg') else None
        if not dim:continue
        img['src']='/blog/images/'+name;small=root/'images/w'/(file.stem.lower()+'-400.webp')
        if img.get('height')=='440':  # a card in the list: 366 px wide on a computer, the full width of a phone
            if small.exists():img['srcset']=f"/blog/images/w/{small.name} 400w, {img['src']} {dim[0]}w";img['sizes']='(max-width:1100px) 100vw, 400px'
        else:img['width'],img['height']=map(str,dim)
        if first:
            first=False;img.attrs.pop('loading',None);img['fetchpriority']='high'
