"""Visitor counters (Google, Facebook) start when the page has loaded, or at the first touch, key or scroll if that comes sooner (12-25).
Calls made before that wait in the counters' own queues, so nothing recorded on the page is lost; only a visitor who leaves before the page
has loaded and without touching it is not counted. Their code (about 410 KB) no longer competes with the page's main photo."""
import re
WAIT=("window.lpLater=window.lpLater||function(f){var d=0,g=function(){if(!d){d=1;f()}};if(document.readyState==='complete')return g();"
      "addEventListener('load',g);['pointerdown','touchstart','keydown','scroll'].forEach(function(n){addEventListener(n,g,{once:true,passive:true})})};")
GTAG=re.compile(r'<script async(?:="")? src="(https://www\.googletagmanager\.com/gtag/js\?id=[\w-]+)"></script>')
FB=re.compile(r's=b\.getElementsByTagName\(e\)\[0\];\s*s\.parentNode\.insertBefore\(t,s\)')
def late_counters(text):
    text,n=GTAG.subn(lambda m:"<script>"+WAIT+"lpLater(function(){var s=document.createElement('script');s.async=true;s.src='"+m[1]+"';document.head.appendChild(s)})</script>",text,count=1)
    return FB.sub("s=b.getElementsByTagName(e)[0];lpLater(function(){s.parentNode.insertBefore(t,s)})",text) if n else text
