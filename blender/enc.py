# frames -> high quality mp4 per shot, inside Blender
import bpy,sys,os
a=dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]); D=a['dir']; O=a['out']
for nm in a['names'].split(','):
    fs=sorted(f for f in os.listdir(D) if f.startswith(nm+'_') and f.endswith('.jpg'))
    if not fs: print('NONE',nm); continue
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render
    im=bpy.data.images.load(os.path.join(D,fs[0])); r.resolution_x,r.resolution_y=im.size; r.fps=24
    se=sc.sequence_editor_create(); st=se.strips if hasattr(se,'strips') else se.sequences
    s=st.new_image(nm,os.path.join(D,fs[0]),1,1)
    for f in fs[1:]: s.elements.append(f)
    s.frame_final_duration=len(fs); sc.frame_start=1; sc.frame_end=len(fs)
    sc.view_settings.view_transform='Standard'; r.use_sequencer=True
    try: r.image_settings.media_type='VIDEO'
    except Exception as e: print(e)
    r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'; r.ffmpeg.ffmpeg_preset='GOOD'; r.ffmpeg.gopsize=12
    out=os.path.join(O,'shot_'+nm+'.mp4'); r.filepath=os.path.join(O,'tmp_'+nm+'.mp4'); r.use_file_extension=False
    bpy.ops.render.render(animation=True); os.replace(r.filepath,out); print('ENC',nm,len(fs),os.path.getsize(out),flush=True)
