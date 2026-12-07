"""Register painted petals along a common root-to-tip axis for hinged motion."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

# Atlas coordinates in the original 1254-square painting. The transformed
# sprites all pivot at (0.5, 0.94) and reach their tip at (0.5, 0.06).
AXES = {
    'rear': (0, (318, 611), (392, 24)),
    'side': (1, (655, 586), (1184, 57)),
    'front': (2, (20, 954), (613, 1042)),
    'cup': (3, (930, 1155), (1092, 676)),
    'bud': (0, (315, 540), (305, 23)),
    'heart': (1, (938, 482), (942, 107)),
}


def paint(sheet, part, size):
    name = part.split('_')[0]
    w, h = sheet.size
    if name in ('mark', 'wave'):
        # Keep the true center of the circle even where the smoke is asymmetric.
        x, y, radius = (313, 906, 291) if name == 'mark' else (923, 910, 316)
        tile = sheet.crop((round((x-radius)*w/1254), round((y-radius)*h/1254),
                           round((x+radius)*w/1254), round((y+radius)*h/1254)))
        tile = tile.resize((size,size), Image.Resampling.LANCZOS).convert('RGB')
        # Fade stray neighboring pixels at the atlas boundary.
        mask = Image.radial_gradient('L').resize(tile.size).point(lambda v: min(255,max(0,(180-v)*10)))
        tile = ImageChops.multiply(tile,Image.merge('RGB',(mask,)*3))
        return luminous(tile)
    cell, (x,y), (tx,ty) = AXES[name]
    u,v = cell%2,cell//2
    tile = sheet.crop((u*w//2,v*h//2,(u+1)*w//2,(v+1)*h//2)).convert('RGB')
    dx,dy = (tx-x)/(.88*size),(ty-y)/(.88*size)
    # Inverse affine map from the common vertical axis to the original brushwork.
    a,b,d,e = -dy,-dx,dx,-dy
    c = x-627*u-size*(.5*a+.94*b)
    f = y-627*v-size*(.5*d+.94*e)
    tile = tile.transform((size,size),Image.Transform.AFFINE,
                          tuple(k*w/1254 for k in (a,b,c,d,e,f)),Image.Resampling.BICUBIC)
    red,green,blue = tile.split()
    if part.endswith('_light'):
        # Only the hot seams brighten during compression.
        alpha = green.point(lambda v: min(255,max(0,(v-35)*2)))
        out = Image.new('RGBA',tile.size,(255,236,146,0))
        out.putalpha(ImageChops.add(alpha,alpha.filter(ImageFilter.GaussianBlur(4)),1.35))
        return out
    # A closed hot contour encloses opaque burgundy paint. Outside the contour,
    # recover the light from black without introducing a black fringe.
    border = red.point(lambda v: 255 if v>102 else 0).filter(ImageFilter.MaxFilter(9))
    ImageDraw.floodfill(border,(0,0),128)
    inside = border.point(lambda v: 0 if v==128 else 255).filter(ImageFilter.MinFilter(11))
    inside = inside.filter(ImageFilter.GaussianBlur(1))
    # The thin tongues at the crown can loop back around empty space.
    inside = ImageChops.darker(inside,red.point(lambda v:min(255,max(0,(v-7)*11))))
    alpha = ImageChops.lighter(inside,red.point(lambda v: 0 if v<9 else v))
    if part.endswith('_glow'):
        hot = Image.merge('RGB',(red,green,blue)).filter(ImageFilter.GaussianBlur(size*.014))
        return luminous(hot).resize((192,192),Image.Resampling.LANCZOS)
    # Undo premultiplication at the translucent fringe only.
    pixels = bytearray(tile.tobytes())
    for i,a in enumerate(alpha.tobytes()):
        if 0<a<255:
            for j in range(3*i,3*i+3):
                pixels[j]=min(255,pixels[j]*255//a)
    tile=Image.frombytes('RGB',tile.size,bytes(pixels))
    if part.endswith(('_left','_right')):
        half = Image.new('L',tile.size)
        ImageDraw.Draw(half).rectangle((0,0,size//2,size),fill=255)
        half = half.filter(ImageFilter.GaussianBlur(1.2))
        if part.endswith('_right'):
            half = ImageChops.invert(half)
        alpha = ImageChops.multiply(alpha,half)
    tile.putalpha(alpha)
    return tile


def luminous(tile):
    # Additive floor art is already painted against black.
    tile = tile.point(lambda v: 0 if v < 5 else v)
    tile.putalpha(tile.getchannel('R').point(lambda v: min(255,v*16)))
    return tile
