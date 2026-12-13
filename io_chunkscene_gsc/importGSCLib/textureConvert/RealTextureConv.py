from struct import unpack, pack, error
import os
import bpy
import math
from io import BytesIO as bio
try:
    from PIL import Image
    blender_image = True
except:
    ModuleNotFoundError: blender_image = False

def embed_png(pil_image, name):
    with bio() as buffer:
        pil_image.save(buffer, format="PNG", compress_level=1)
        
        png_data = buffer.getvalue()
        
    texture = bpy.data.images.new(name=name, width=pil_image.width, height=pil_image.height, alpha=True)
    
    texture.filepath_raw = name + ".png"
    texture.source = "FILE"
    texture.file_format = "PNG"
    
    texture.pack(data=png_data, data_len=len(png_data))
    
    texture.reload()
    texture.use_fake_user = True
    
    return texture

def read_tsts(f):
    f.seek(0)
    Chunks = f.read()
    f.seek(0)

    indexs=[]
    rgba=[]

    ii=0

    while f.tell() < len(Chunks):
        
        previous_offset = f.tell()
        Chunk = f.read(4)
        if Chunk == b"\x0E\x00\x00\x00":
            f.seek(-60,1)
            width = unpack("<H", f.read(2))[0]
            type1 = unpack("<H", f.read(2))[0]
            height = unpack("<H", f.read(2))[0]
            type2 = unpack("<H", f.read(2))[0]
            pitch = unpack("<I", f.read(4))[0]
            flag1 = unpack("B", f.read(1))[0]
            flag2 = unpack("B", f.read(1))[0]
            flag3 = unpack("B", f.read(1))[0]
            flag4 = unpack("B", f.read(1))[0]&0x80
            imgSize1 = unpack("<I", f.read(4))[0]
            imgSize2 = unpack("<I", f.read(4))[0]
            type3 = unpack("<I", f.read(4))[0]
            type4 = unpack("<I", f.read(4))[0]
            if type4 == 0:
                textureRumble1 = unpack("B", f.read(1))[0]
                bitmaskFlag1 = unpack("B", f.read(1))[0]
                zero1 = unpack("B", f.read(1))[0]
                flags1a = unpack("B", f.read(1))[0]
                zero2 = unpack("<I", f.read(4))[0]
                zero3 = unpack("<I", f.read(4))[0]
                textureRumble2 = unpack("B", f.read(1))[0]
                bitmaskFlag2 = unpack("B", f.read(1))[0]
                zero2 = unpack("B", f.read(1))[0]
                flags2a = unpack("B", f.read(1))[0]
                type5 = unpack("B", f.read(1))[0]
                value1 = unpack("B", f.read(1))[0]
                zero3 = unpack("<H", f.read(2))[0]
                depth = unpack(">I", f.read(4))[0]
                size_1aa = unpack("<I", f.read(4))[0]
                zero4 = unpack("<I", f.read(4))[0]
                zero5 = unpack("<I", f.read(4))[0]
                zero6 = unpack("<I", f.read(4))[0]
                flags1 = unpack("<I", f.read(4))[0]
                zero7 = unpack("<I", f.read(4))[0]
                comprWidth = unpack("<I", f.read(4))[0]
                comprHeight = unpack("<I", f.read(4))[0]
                flags2 = unpack("<I", f.read(4))[0]
                zero8 = unpack("<I", f.read(4))[0]
                zero9 = unpack("<I", f.read(4))[0]
                zero10 = unpack("<I", f.read(4))[0]
                flags3 = unpack("<I", f.read(4))[0]
                zero11 = unpack("<I", f.read(4))[0]
                palleteOffset = unpack("<H", f.read(2))[0]
                f.seek(14,1)
                if blender_image:
                    if type5 == 3:
                        if palleteOffset == 0x8080:
                            numColors = 256

                            parts = numColors // 32
                            stripes = 2
                            colors = 8
                            blocks_ = 2

                            raw_pallete = [
                                unpack("4B", f.read(4))
                                for _ in range(numColors)
                            ]
                            pallete = []

                            for part in range(parts):
                                for block in range(blocks_):
                                    for stripe in range(stripes):
                                        for color in range(colors):
                                            idx = (
                                                part * colors * stripes * blocks_
                                                + block * colors
                                                + stripe * stripes * colors
                                                + color
                                            )

                                            r,g,b,a = raw_pallete[idx]
                                            pallete.append((r,g,b,a*2+1))

                            f.seek(32,1)
                            size1abc = unpack("<I", f.read(4))[0]
                            size2abc = unpack("<I", f.read(4))[0]
                            type1abc = unpack("<I", f.read(4))[0]
                            type2abc = unpack("<I", f.read(4))[0]
                            if type2abc != 0:
                                padsize1 = unpack("<I", f.read(4))[0]
                                f.seek(padsize1,1)
                                f.seek(48,1)
                            elif type2abc == 0:
                                f.seek(48,1)

                            compressionWidth1 = unpack("<I", f.read(4))[0]
                            compressionHeight1 = unpack("<I", f.read(4))[0]
                            f.seek(40,1)

                            if compressionWidth1 == width and compressionHeight1 == height:
                                indexed_data = f.read(width*height)
                                pixels=[]
                                for idx in indexed_data:
                                    r,g,b,a = pallete[idx]
                                    pixels.extend((r,g,b,a))
                                    
                                if len(pixels) == width*height*4:
                                    

                                    pil_image = Image.frombytes(
                                            "P",
                                            (width, height),
                                            indexed_data
                                    )
                                    rgba_pallete = bytes(
                                        c for rgba in pallete for c in rgba
                                    )
                                    pil_image.putpalette(
                                        rgba_pallete,
                                        rawmode="RGBA"
                                    )

                                    pil_image = pil_image.convert("RGBA")

                                    #pil_image = pil_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


                                    pixels = [
                                        c / (127 if i % 4 == 3 else 255)
                                        for i, c in enumerate(pil_image.tobytes())
                                    ]
                                    

                                    texture = embed_png(pil_image, f"GSC_0x8080_{f.tell():X}")
                                else:
                                    print(len(pixels))

                    elif type5 == 2:
                        if palleteOffset == 0x8080:
                            numColors = 256

                            parts = numColors // 32
                            stripes = 2
                            colors = 8
                            blocks_ = 2

                            raw_pallete = [
                                unpack("4B", f.read(4))
                                for _ in range(numColors)
                            ]
                            pallete = []

                            for part in range(parts):
                                for block in range(blocks_):
                                    for stripe in range(stripes):
                                        for color in range(colors):
                                            idx = (
                                                part * colors * stripes * blocks_
                                                + block * colors
                                                + stripe * stripes * colors
                                                + color
                                            )

                                            r,g,b,a = raw_pallete[idx]
                                            pallete.append((r*0,g*0,b*0,127))

                            f.seek(32,1)
                            size1abc = unpack("<I", f.read(4))[0]
                            size2abc = unpack("<I", f.read(4))[0]
                            type1abc = unpack("<I", f.read(4))[0]
                            type2abc = unpack("<I", f.read(4))[0]
                            if type2abc != 0:
                                padsize1 = unpack("<I", f.read(4))[0]
                                f.seek(padsize1,1)
                                f.seek(48,1)
                            elif type2abc == 0:
                                f.seek(48,1)

                            compressionWidth1 = unpack("<I", f.read(4))[0]
                            compressionHeight1 = unpack("<I", f.read(4))[0]
                            f.seek(40,1)

                            if compressionWidth1 == width and compressionHeight1 == height:
                                indexed_data = f.read(width*height)
                                pixels=[]
                                for idx in indexed_data:
                                    r,g,b,a = pallete[idx]
                                    pixels.extend((r,g,b,a))
                                    
                                if len(pixels) == width*height*4:
                                    

                                    pil_image = Image.frombytes(
                                            "P",
                                            (width, height),
                                            indexed_data
                                    )
                                    rgba_pallete = bytes(
                                        c for rgba in pallete for c in rgba
                                    )
                                    pil_image.putpalette(
                                        rgba_pallete,
                                        rawmode="RGBA"
                                    )

                                    pil_image = pil_image.convert("RGBA")

                                    pil_image = pil_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


                                    pixels = [
                                        c / (127 if i % 4 == 3 else 255)
                                        for i, c in enumerate(pil_image.tobytes())
                                    ]
                                    

                                    texture = bpy.data.images.new(name="GSC_0x8080",width=width,height=height,alpha=True)
                                    texture.pixels.foreach_set(pixels)
                                    texture.update()
                                    texture.pack()
                                else:
                                    print(len(pixels))

                else:
                    if type5 == 3:
                        if palleteOffset == 0x8080:
                            numColors = 256

                            parts = numColors // 32
                            stripes = 2
                            colors = 8
                            blocks_ = 2

                            raw_pallete = [
                                unpack("4B", f.read(4))
                                for _ in range(numColors)
                            ]
                            pallete = []

                            for part in range(parts):
                                for block in range(blocks_):
                                    for stripe in range(stripes):
                                        for color in range(colors):
                                            idx = (
                                                part * colors * stripes * blocks_
                                                + block * colors
                                                + stripe * stripes * colors
                                                + color
                                            )

                                            r,g,b,a = raw_pallete[idx]
                                            pallete.append((r/255,g/255,b/255,a/127))

                            f.seek(32,1)
                            size1abc = unpack("<I", f.read(4))[0]
                            size2abc = unpack("<I", f.read(4))[0]
                            type1abc = unpack("<I", f.read(4))[0]
                            type2abc = unpack("<I", f.read(4))[0]
                            if type2abc != 0:
                                padsize1 = unpack("<I", f.read(4))[0]
                                f.seek(padsize1,1)
                                f.seek(48,1)
                            elif type2abc == 0:
                                f.seek(48,1)

                            compressionWidth1 = unpack("<I", f.read(4))[0]
                            compressionHeight1 = unpack("<I", f.read(4))[0]
                            f.seek(40,1)

                            if compressionWidth1 == width and compressionHeight1 == height:
                                indexed_data = f.read(width*height)
                                pixels=[]
                                for idx in indexed_data:
                                    r,g,b,a = pallete[idx]
                                    pixels.extend((r,g,b,a))
                                    
                                if len(pixels) == width*height*4:
                                    

                                    pil_image = Image.frombytes(
                                            "P",
                                            (width, height),
                                            indexed_data
                                    )
                                    rgba_pallete = bytes(
                                        c for rgba in pallete for c in rgba
                                    )
                                    pil_image.putpalette(
                                        rgba_pallete,
                                        rawmode="RGBA"
                                    )

                                    pil_image = pil_image.convert("RGBA")

                                    pil_image = pil_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


                                    pixels = [
                                        c / (127 if i % 4 == 3 else 255)
                                        for i, c in enumerate(pil_image.tobytes())
                                    ]
                                    

                                    texture = bpy.data.images.new(name="GSC_0x8080",width=width,height=height,alpha=True)
                                    texture.pixels.foreach_set(pixels)
                                    texture.update()
                                    texture.pack()
                                else:
                                    print(len(pixels))
                    elif type5 == 2:
                        if palleteOffset == 0x8080:
                            numColors = 256

                            parts = numColors // 32
                            stripes = 2
                            colors = 8
                            blocks_ = 2

                            raw_pallete = [
                                unpack("4B", f.read(4))
                                for _ in range(numColors)
                            ]
                            pallete = []

                            for part in range(parts):
                                for block in range(blocks_):
                                    for stripe in range(stripes):
                                        for color in range(colors):
                                            idx = (
                                                part * colors * stripes * blocks_
                                                + block * colors
                                                + stripe * stripes * colors
                                                + color
                                            )

                                            r,g,b,a = raw_pallete[idx]
                                            pallete.append((r*0,g*0,b*0,1))

                            f.seek(32,1)
                            size1abc = unpack("<I", f.read(4))[0]
                            size2abc = unpack("<I", f.read(4))[0]
                            type1abc = unpack("<I", f.read(4))[0]
                            type2abc = unpack("<I", f.read(4))[0]
                            if type2abc != 0:
                                padsize1 = unpack("<I", f.read(4))[0]
                                f.seek(padsize1,1)
                                f.seek(48,1)
                            elif type2abc == 0:
                                f.seek(48,1)

                            compressionWidth1 = unpack("<I", f.read(4))[0]
                            compressionHeight1 = unpack("<I", f.read(4))[0]
                            f.seek(40,1)

                            if compressionWidth1 == width and compressionHeight1 == height:
                                indexed_data = f.read(width*height)
                                pixels=[]
                                for idx in indexed_data:
                                    r,g,b,a = pallete[idx]
                                    pixels.extend((r,g,b,a))
                                    
                                if len(pixels) == width*height*4:
                                    

                                    pil_image = Image.frombytes(
                                            "P",
                                            (width, height),
                                            indexed_data
                                    )
                                    rgba_pallete = bytes(
                                        c for rgba in pallete for c in rgba
                                    )
                                    pil_image.putpalette(
                                        rgba_pallete,
                                        rawmode="RGBA"
                                    )

                                    pil_image = pil_image.convert("RGBA")

                                    pil_image = pil_image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


                                    pixels = [
                                        c / (127 if i % 4 == 3 else 255)
                                        for i, c in enumerate(pil_image.tobytes())
                                    ]
                                    

                                    texture = bpy.data.images.new(name="GSC_0x8080",width=width,height=height,alpha=True)
                                    texture.pixels.foreach_set(pixels)
                                    texture.update()
                                    texture.pack()
                                else:
                                    print(len(pixels))
                                    
        if f.tell() <= previous_offset:
            print("loop stuck")
            break
                    
