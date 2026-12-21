PI = 3.141592653589793

def nu_atan(x):
    if x < 0:
        return -nu_atan(-x)
    if x > 1:
        return PI / 2 - nu_atan(1/x)

    return (PI / 4) * x - x * (x - 1) * (
        0.2447 + 0.0663 * x
    )

def nu_atan2(y, x):
    if x > 0:
        return nu_atan(y / x)

    elif x < 0 and y >= 0:
        return nu_atan(y / x) + PI

    elif x < 0 and y < 0:
        return nu_atan(y / x) - PI

    elif x == 0 and y > 0:
        return PI / 2

    elif x == 0 and y < 0:
        return -PI / 2

    else:
        return 0.0

def nu_acos(x):
    if x < -1.0 or x > 1.0:
        return ValueError("numath domain nuerror")
    return nu_atan2((1.0 - x*x)**0.5, x)

def nu_acos_clamped(x):
    if x > 1.0:
        x = 1.0

    elif x < -1.0:
        x = -1.0
    return nu_atan2((1.0 - x*x)**0.5, x)

def nu_atan3(y, x, z):
    horizontal = nu_atan2(y, x)

    distance = (x*x+y*y) ** 0.5

    vertical = nu_atan2(z, distance)

    return horizontal, vertical

def nu_atan4(y, x, z, w):
    a = nu_atan2(y,x)
    b = nu_atan2(z, (x*x + y*y)**0.5)
    c = nu_atan2(w, (x*x + y*y + z*z)**0.5)

    return a, b, c

def nu_balancetexrgba(r,g,b,a):
    r = max(0.0, min(1.0, r))
    g = max(0.0, min(1.0, g))
    b = max(0.0, min(1.0, b))
    a = max(0.0, min(1.0, a))

    return r, g, b, a

def nu_balancergbatex127(r,g,b,a):
    return nu_balancetexrgba(r / 255.0, g / 255, b / 255, a / 127)

def nu_balancevcolrgba(r,g,b,a):
    r = max(0.0, min(1.0, r))
    g = max(0.0, min(1.0, g))
    b = max(0.0, min(1.0, b))
    a = max(0.0, min(1.0, a))

    return r, g, b, a

def nu_balancergbavcol127(r,g,b,a):
    return nu_balancevcolrgba(r / 127.0, g / 127, b / 127, a / 127)

def nu_balanceuv(u, v):
    return u % 1.0, v % 1.0

def nu_balance2(x, y):
    length = (x*x + y*y) ** 0.5

    if length == 0:
        return 0.0, 0.0

    return x / length, y / length

def nu_balance3(x, y, z):
    length = (x*x + y*y + z*z) ** 0.5

    if length == 0:
        return 0.0, 0.0, 0.0

    return x / length, y / length, z / length

def nu_balance4(x, y, z, w):
    length = (x*x + y*y + z*z + w*w) ** 0.5

    if length == 0:
        return 0.0, 0.0, 0.0, 0.0

    return x / length, y / length, z / length, w / length

def nu_matrix_balance4x3(m1,m2,m3,m4,m5,m6,m7,m8,m9,m10,m11,m12):
    m1, m2, m3 = nu_balance3(m1, m2, m3)
    m4, m5, m6 = nu_balance3(m4, m5, m6)
    m7, m8, m9 = nu_balance3(m7, m8, m9)

    return(m1,m2,m3,m4,m5,m6,m7,m8,m9,m10,m11,m12)

def nu_matrix_balance4x4(m1,m2,m3,m4,m5,m6,m7,m8,m9,m10,m11,m12,m13,m14,m15,m16):
    m1, m2, m3 = nu_balance3(m1, m2, m3)
    m5, m6, m7 = nu_balance3(m5, m6, m7)
    m9, m10, m11 = nu_balance3(m9, m10, m11)

    return(m1,m2,m3,m4,m5,m6,m7,m8,m9,m10,m11,m12,m13,m14,m15,m16)


