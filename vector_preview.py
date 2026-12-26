"""Offline vector proof for generated comic meshes only. Run inside Blender with pycairo and Pillow."""
import bpy, math, sys, subprocess
from pathlib import Path
import cairo
from PIL import Image, ImageFilter

def render(path):
    sc=bpy.context.scene
    w,h=sc.render.resolution_x,sc.render.resolution_y
    if any(o.type=='MESH' and o.active_material.name.startswith('Drawing') for o in sc.objects):
        raise ValueError('Use Cycles for textured characters.')
    meshes={o:[(v.co.x,v.co.z) for v in o.data.vertices] for o in sc.objects if o.type=='MESH'}
    order=sorted((o for o in sc.objects if o.type in ('MESH','FONT','CURVE') and not o.hide_render),
                 key=lambda o:-o.location.y)
    with subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pixel_format','bgra',
            '-video_size',f'{w}x{h}','-framerate',str(sc.render.fps),'-i','pipe:0','-an',
            '-c:v','libx264','-threads','3','-crf','14','-pix_fmt','yuv420p',str(path)],stdin=subprocess.PIPE) as proc:
        for f in range(1,sc.frame_end+1):
            sc.frame_set(f)
            cam=sc.camera
            cx,cy,cz=cam.location
            surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h)
            ctx=cairo.Context(surface)
            distant=True
            for o in order:
                x,y,z=o.location
                sx,_,sz=o.scale
                if not sx or not sz:
                    continue
                if distant and y<2.5:
                    surface.flush()
                    im=Image.frombytes('RGBA',(w,h),bytes(surface.get_data()))
                    surface.get_data()[:]=im.filter(ImageFilter.GaussianBlur(w/580)).tobytes()
                    surface.mark_dirty()
                    distant=False
                ratio=w*cam.data.lens/cam.data.sensor_width/(y-cy)
                ctx.save()
                ctx.new_path()
                ctx.translate(w/2+(x-cx)*ratio,h/2-(z-cz)*ratio)
                ctx.rotate(o.rotation_euler.y)
                color=tuple(v/255 for v in bytes.fromhex(o.active_material.name))
                ctx.set_source_rgb(*color)
                if o.type=='FONT':
                    ctx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
                    lines=o.data.body.splitlines()
                    ctx.set_font_size(.071*ratio)
                    width=max(ctx.text_extents(line).width for line in lines)
                    ctx.set_font_size(.071*ratio*min(1,.59*ratio/max(width,1)))
                    for i,line in enumerate(lines):
                        box=ctx.text_extents(line)
                        ctx.move_to(-box.width/2-box.x_bearing,(i-(len(lines)-1)/2)*.083*ratio-box.height/2-box.y_bearing)
                        ctx.show_text(line)
                elif o.type=='CURVE':
                    r=sx*ratio
                    thickness=2*r*o.data.bevel_depth
                    ctx.arc(0,0,r,0,math.tau)
                    for mult,alpha in ((5,.07),(2,.15),(1,.96)):
                        ctx.set_source_rgba(*color,alpha)
                        ctx.set_line_width(thickness*mult)
                        ctx.stroke_preserve()
                    ctx.new_path()
                else:
                    if o.name=='Corona':
                        glow=cairo.RadialGradient(0,0,0,0,0,.18*sx*ratio)
                        glow.add_color_stop_rgba(0,0,.82,1,.79)
                        glow.add_color_stop_rgba(1,0,.82,1,0)
                        ctx.set_source(glow)
                        ctx.paint()
                        ctx.set_source_rgb(*color)
                    ctx.scale(sx*ratio,-sz*ratio)
                    for a,b in meshes[o]:
                        ctx.line_to(a,b)
                    ctx.fill()
                ctx.restore()
            surface.flush()
            proc.stdin.write(surface.get_data())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg failed')
if __name__=='__main__':
    render(Path(sys.argv[-1]))
