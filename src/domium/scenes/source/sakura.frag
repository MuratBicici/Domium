// The 'sakura' scene of Domium's cover, as GLSL 1.20 taken out of sakura.qsb (the gallery's compiled shader;
// its uniforms keep their first names). To change a scene, edit this and compile it again with Qt's qsb tool:
//   qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o sakura.qsb sakura.frag   (after turning it back into Vulkan-style GLSL 440)
#version 120

struct buf
{
    mat4 qt_Matrix;
    float qt_Opacity;
    float zaman;
    float kose;
    float bos;
    vec4 zemin;
    vec4 vurgu;
    vec4 vurgu2;
    vec4 metin;
    vec2 boyut;
};

uniform buf _248;

varying vec2 qt_TexCoord0;

float h2(vec2 p)
{
    vec3 q = fract(p.xyx * 0.103100001811981201171875);
    q += vec3(dot(q, q.yzx + vec3(33.3300018310546875)));
    return fract((q.x + q.y) * q.z);
}

float gur(vec2 p)
{
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = (f * f) * (vec2(3.0) - (f * 2.0));
    vec2 param = i;
    vec2 param_1 = i + vec2(1.0, 0.0);
    vec2 param_2 = i + vec2(0.0, 1.0);
    vec2 param_3 = i + vec2(1.0);
    return mix(mix(h2(param), h2(param_1), f.x), mix(h2(param_2), h2(param_3), f.x), f.y);
}

float fbm(inout vec2 p)
{
    float s = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++)
    {
        vec2 param = p;
        s += (a * gur(param));
        p = (mat2(vec2(1.60000002384185791015625, 1.2000000476837158203125), vec2(-1.2000000476837158203125, 1.60000002384185791015625)) * p) + vec2(7.30000019073486328125);
        a *= 0.5;
    }
    return s;
}

float sirt(float x, float t)
{
    vec2 param = vec2(x, t);
    vec2 param_1 = vec2(x * 2.2999999523162841796875, t + 5.0);
    vec2 param_2 = vec2(x * 5.099999904632568359375, t + 9.0);
    vec2 param_3 = vec2(x * 11.0, t + 3.0);
    return (((gur(param) * 0.550000011920928955078125) + (gur(param_1) * 0.2800000011920928955078125)) + (gur(param_2) * 0.119999997317790985107421875)) + (gur(param_3) * 0.0500000007450580596923828125);
}

float sat(float x)
{
    return clamp(x, 0.0, 1.0);
}

float h1(float n)
{
    return fract(sin(n * 127.09999847412109375) * 43758.546875);
}

mat2 don(float a)
{
    float c = cos(a);
    float s = sin(a);
    return mat2(vec2(c, -s), vec2(s, c));
}

float yaprak(inout vec2 q, float boy)
{
    q /= vec2(boy);
    float r = length(q * vec2(1.0, 1.5499999523162841796875));
    float u = (smoothstep(0.3499999940395355224609375, 1.0, q.x) * (1.0 - smoothstep(0.0, 0.2199999988079071044921875, abs(q.y)))) * 0.550000011920928955078125;
    return 1.0 - smoothstep(0.819999992847442626953125, 1.0, r + u);
}

vec3 sahne(vec2 p, float en, float px)
{
    vec3 gece = _248.zemin.xyz;
    vec3 a = _248.vurgu.xyz;
    vec3 b = _248.vurgu2.xyz;
    vec3 ak = mix(_248.metin.xyz, b, vec3(0.1500000059604644775390625));
    vec3 c = mix(mix(gece, a, vec3(0.300000011920928955078125)), mix(gece, b, vec3(0.62000000476837158203125)), vec3(smoothstep(0.0, 0.7200000286102294921875, p.y)));
    vec2 param = vec2((p.x * 1.39999997615814208984375) - (_248.zaman * 0.0199999995529651641845703125), p.y * 4.19999980926513671875);
    float _466 = fbm(param);
    float bulut = _466;
    c = mix(c, mix(b, ak, vec3(0.3499999940395355224609375)), vec3(smoothstep(0.4799999892711639404296875, 0.85000002384185791015625, bulut) * 0.319999992847442626953125));
    vec2 m = p - vec2(en * 0.660000026226043701171875, 0.36000001430511474609375);
    float r = length(m);
    c += (mix(b, ak, vec3(0.5)) * ((0.300000011920928955078125 * exp((-r) * 4.19999980926513671875)) + (0.119999997317790985107421875 * exp((-r) * 1.60000002384185791015625))));
    float ay = 1.0 - smoothstep(0.2249999940395355224609375 - px, 0.2249999940395355224609375 + px, r);
    vec2 param_1 = (m * 7.0) + vec2(3.0);
    float _528 = fbm(param_1);
    vec3 ayr = mix(ak, b, vec3(0.100000001490116119384765625 + (0.300000011920928955078125 * smoothstep(0.3499999940395355224609375, 0.75, _528)))) * (0.9700000286102294921875 - (0.180000007152557373046875 * smoothstep(0.0, 0.23000000417232513427734375, length(m + vec2(0.0599999986588954925537109375)))));
    c = mix(c, ayr, vec3(ay));
    c = mix(c, mix(b, ak, vec3(0.3499999940395355224609375)), vec3((ay * smoothstep(0.5, 0.800000011920928955078125, bulut)) * 0.5));
    for (int i = 0; i < 3; i++)
    {
        float k = float(i);
        float param_2 = ((p.x * (1.10000002384185791015625 + (k * 0.5))) + (k * 13.69999980926513671875)) + ((_248.zaman * 0.0040000001899898052215576171875) * (k + 1.0));
        float param_3 = (k * 4.0) + 1.0;
        float y = (0.800000011920928955078125 - (k * 0.0)) - ((0.3400000035762786865234375 - (k * 0.0900000035762786865234375)) * sirt(param_2, param_3));
        vec3 d = mix(mix(a, b, vec3(0.5)), gece, vec3(0.36000001430511474609375 + (k * 0.23999999463558197021484375)));
        c = mix(c, mix(d, mix(b, ak, vec3(0.300000011920928955078125)), vec3((0.4000000059604644775390625 * smoothstep(0.0, 0.2599999904632568359375, p.y - y)) * (1.0 - (k * 0.2800000011920928955078125)))), vec3(smoothstep(-px, px, p.y - y)));
    }
    vec2 d_1 = p + vec2(0.0040000001899898052215576171875 * sin(_248.zaman * 0.89999997615814208984375), (0.006000000052154064178466796875 * sin((_248.zaman * 1.10000002384185791015625) + (p.x * 4.0))) * p.x);
    float dy = ((0.054999999701976776123046875 + (d_1.x * 0.20000000298023223876953125)) + (0.0350000001490116119384765625 * sin(d_1.x * 8.0))) - ((d_1.x * d_1.x) * 0.100000001490116119384765625);
    float param_4 = d_1.x / 0.949999988079071044921875;
    float kal = mix(0.01600000075995922088623046875, 0.0030000000260770320892333984375, sat(param_4));
    float dal = (1.0 - smoothstep(kal - px, kal + px, abs(d_1.y - dy))) * step(d_1.x, 0.949999988079071044921875);
    float dy2 = (0.100000001490116119384765625 + ((d_1.x - 0.25) * (-0.2599999904632568359375))) + (0.0199999995529651641845703125 * sin(d_1.x * 14.0));
    dal = max(dal, ((1.0 - smoothstep(0.0040000001899898052215576171875, 0.0040000001899898052215576171875 + (2.0 * px), abs(d_1.y - dy2))) * step(0.2199999988079071044921875, d_1.x)) * step(d_1.x, 0.62000000476837158203125));
    c = mix(c, gece * 0.75, vec3(dal));
    for (int i_1 = 0; i_1 < 34; i_1++)
    {
        float k_1 = float(i_1);
        float param_5 = k_1 + 0.300000011920928955078125;
        float x = 0.0199999995529651641845703125 + (h1(param_5) * 0.920000016689300537109375);
        float param_6 = k_1 + 8.0;
        float ust = (step(0.660000026226043701171875, h1(param_6)) * step(0.23999999463558197021484375, x)) * step(x, 0.62000000476837158203125);
        float y_1 = mix(((0.054999999701976776123046875 + (x * 0.20000000298023223876953125)) + (0.0350000001490116119384765625 * sin(x * 8.0))) - ((x * x) * 0.100000001490116119384765625), (0.100000001490116119384765625 + ((x - 0.25) * (-0.2599999904632568359375))) + (0.0199999995529651641845703125 * sin(x * 14.0)), ust);
        float param_7 = k_1 + 4.0;
        vec2 q = d_1 - vec2(x, y_1 + ((h1(param_7) - 0.5) * 0.085000000894069671630859375));
        float param_8 = k_1 + 2.0;
        float boy = 0.0199999995529651641845703125 + (0.0170000009238719940185546875 * h1(param_8));
        float param_9 = k_1 * 2.099999904632568359375;
        q = don(param_9) * q;
        float ac = atan(q.y, q.x);
        float R = boy * (0.7200000286102294921875 + (0.2800000011920928955078125 * abs(cos(ac * 2.5))));
        float l = length(q);
        float param_10 = k_1 + 6.0;
        vec3 ren = mix(mix(b, ak, vec3(0.3499999940395355224609375 + (0.5 * h1(param_10)))), mix(b, gece, vec3(0.25)), vec3(1.0 - smoothstep(0.0, boy * 0.75, l)));
        c = mix(c, ren, vec3(1.0 - smoothstep(R - (1.5 * px), R + px, l)));
        c = mix(c, mix(ak, vec3(1.0), vec3(0.4000000059604644775390625)), vec3(1.0 - smoothstep(boy * 0.119999997317790985107421875, (boy * 0.119999997317790985107421875) + (1.5 * px), l)));
    }
    for (int i_2 = 0; i_2 < 34; i_2++)
    {
        float k_2 = float(i_2);
        float param_11 = k_2 + 0.699999988079071044921875;
        float der = h1(param_11);
        float hiz = 0.04500000178813934326171875 + (0.07500000298023223876953125 * der);
        float param_12 = k_2 * 3.099999904632568359375;
        float t = (_248.zaman * hiz) + (h1(param_12) * 7.0);
        float tur = floor(t);
        float param_13 = k_2 + (tur * 17.0);
        vec2 o = vec2((fract((h1(param_13) + (fract(t) * 0.300000011920928955078125)) + (0.0199999995529651641845703125 * sin((_248.zaman * 0.89999997615814208984375) + (k_2 * 2.0)))) * (en + 0.20000000298023223876953125)) - 0.100000001490116119384765625, (fract(t) * 1.2000000476837158203125) - 0.100000001490116119384765625);
        float param_14 = ((_248.zaman * (0.5 + der)) + (k_2 * 2.400000095367431640625)) + (sin(_248.zaman + k_2) * 0.60000002384185791015625);
        vec2 q_1 = don(param_14) * (p - o);
        q_1.y /= (0.300000011920928955078125 + (0.699999988079071044921875 * abs(sin((_248.zaman * (0.800000011920928955078125 + der)) + k_2))));
        float bul = mix(0.100000001490116119384765625, 0.0199999995529651641845703125, der);
        vec2 param_15 = q_1;
        float param_16 = 0.01600000075995922088623046875 + ((0.026000000536441802978515625 * der) * der);
        float _1050 = yaprak(param_15, param_16);
        float f = _1050;
        float param_17 = k_2 + 5.0;
        float param_18 = (q_1.x * 30.0) + 0.5;
        c = mix(c, mix(mix(b, ak, vec3(0.3499999940395355224609375 + (0.449999988079071044921875 * h1(param_17)))), b, vec3(0.3499999940395355224609375 * sat(param_18))), vec3((f * (0.62000000476837158203125 + (0.37999999523162841796875 * der))) * (1.0 - bul)));
    }
    return c;
}

void main()
{
    float en = _248.boyut.x / _248.boyut.y;
    float px = 1.0 / _248.boyut.y;
    vec2 p = vec2(qt_TexCoord0.x * en, qt_TexCoord0.y);
    vec2 param = p;
    float param_1 = en;
    float param_2 = px;
    vec3 c = sahne(param, param_1, param_2);
    c = mix(c, _248.zemin.xyz * 0.800000011920928955078125, vec3((0.62000000476837158203125 * smoothstep(0.62000000476837158203125, 0.100000001490116119384765625, qt_TexCoord0.x)) * smoothstep(0.300000011920928955078125, 0.560000002384185791015625, p.y)));
    c = mix(c, _248.zemin.xyz, vec3((smoothstep(0.5, 0.9700000286102294921875, p.y) * 0.959999978542327880859375) + (step(0.98500001430511474609375, p.y) * 0.039999999105930328369140625)));
    vec2 param_3 = gl_FragCoord.xy;
    c += vec3((h2(param_3) - 0.5) / 160.0);
    vec2 q = vec2((abs(qt_TexCoord0.x - 0.5) * _248.boyut.x) - ((_248.boyut.x * 0.5) - _248.kose), _248.kose - (qt_TexCoord0.y * _248.boyut.y));
    float a = 1.0 - smoothstep(-0.60000002384185791015625, 0.60000002384185791015625, length(max(q, vec2(0.0))) - _248.kose);
    gl_FragData[0] = (vec4(c, 1.0) * a) * _248.qt_Opacity;
}

