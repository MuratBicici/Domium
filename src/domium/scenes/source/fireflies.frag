// The 'fireflies' scene of Domium's cover, as GLSL 1.20 taken out of fireflies.qsb (the gallery's compiled shader;
// its uniforms keep their first names). To change a scene, edit this and compile it again with Qt's qsb tool:
//   qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o fireflies.qsb fireflies.frag   (after turning it back into Vulkan-style GLSL 440)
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

uniform buf _167;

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

float h1(float n)
{
    return fract(sin(n * 127.09999847412109375) * 43758.546875);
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

vec3 sahne(vec2 p, float en, float px)
{
    vec3 gece = _167.zemin.xyz;
    vec3 a = _167.vurgu.xyz;
    vec3 b = _167.vurgu2.xyz;
    vec3 ak = _167.metin.xyz;
    vec2 is = vec2(en * 0.62000000476837158203125, 0.20000000298023223876953125);
    vec3 c = mix(mix(gece, a, vec3(0.5)), mix(gece, a, vec3(0.2199999988079071044921875)), vec3(smoothstep(0.100000001490116119384765625, 0.89999997615814208984375, p.y)));
    float r = length((p - is) * vec2(0.800000011920928955078125, 1.0));
    c += (mix(a, ak, vec3(0.449999988079071044921875)) * ((0.4199999868869781494140625 * exp((-r) * 3.400000095367431640625)) + (0.100000001490116119384765625 * exp((-r) * 1.2000000476837158203125))));
    float aci = atan(p.x - is.x, (p.y - is.y) + 0.3499999940395355224609375);
    vec2 param = vec2((aci * 9.0) + (_167.zaman * 0.0500000007450580596923828125), 2.0);
    vec2 param_1 = vec2((aci * 23.0) - (_167.zaman * 0.07999999821186065673828125), 5.0);
    float hz = smoothstep(0.449999988079071044921875, 0.89999997615814208984375, (gur(param) * 0.699999988079071044921875) + (0.300000011920928955078125 * gur(param_1)));
    for (int i = 0; i < 4; i++)
    {
        float k = float(i);
        float ol = 10.0 - (k * 2.5);
        float x = ((p.x * ol) + (k * 5.30000019073486328125)) + ((_167.zaman * 0.01200000010430812835693359375) * (k + 1.0));
        float g = 0.0;
        for (int j = -1; j < 2; j++)
        {
            float n = floor(x) + float(j);
            float param_2 = n + (k * 11.0);
            float ce = (n + 0.5) + ((h1(param_2) - 0.5) * 0.60000002384185791015625);
            float param_3 = (n * 2.0) + k;
            float eg = (h1(param_3) - 0.5) * 0.3499999940395355224609375;
            float param_4 = n + (k * 3.0);
            float ka = ((0.054999999701976776123046875 + (0.085000000894069671630859375 * h1(param_4))) * (1.0 + (0.89999997615814208984375 * smoothstep(0.550000011920928955078125, 0.949999988079071044921875, p.y)))) * (0.800000011920928955078125 + (k * 0.1599999964237213134765625));
            float u = abs(((x - ce) - (eg * (p.y - 0.5))) - (0.0500000007450580596923828125 * sin((p.y * 9.0) + n)));
            g = max(g, 1.0 - smoothstep(ka - (px * ol), ka + (px * ol), u));
            for (int m = 0; m < 2; m++)
            {
                float s = float(m);
                float param_5 = (n + (s * 5.0)) + k;
                float yo = (h1(param_5) > 0.5) ? 1.0 : (-1.0);
                float param_6 = ((n * 3.0) + s) + (k * 7.0);
                float by = 0.100000001490116119384765625 + (0.36000001430511474609375 * h1(param_6));
                float dx = (x - ce) * yo;
                float param_7 = n + s;
                float dy = (by - (dx * (0.100000001490116119384765625 + (0.100000001490116119384765625 * h1(param_7))))) - (0.0199999995529651641845703125 * sin(dx * 9.0));
                g = max(g, ((1.0 - smoothstep(0.006000000052154064178466796875, 0.006000000052154064178466796875 + (2.0 * px), abs(p.y - dy) + (dx * 0.0040000001899898052215576171875))) * step(0.0, dx)) * step(dx, 0.89999997615814208984375));
            }
        }
        vec2 param_8 = vec2(((p.x * (6.0 + k)) + (k * 9.0)) + (0.100000001490116119384765625 * sin((_167.zaman * 0.5) + (p.y * 6.0))), (p.y * 7.0) + k);
        float _657 = fbm(param_8);
        float ya = smoothstep(0.5, 0.60000002384185791015625, (_657 + 0.300000011920928955078125) - (p.y * (1.5499999523162841796875 - (k * 0.119999997317790985107421875))));
        g = max(g, ya * (0.550000011920928955078125 + (0.1500000059604644775390625 * k)));
        vec3 t = mix(mix(a, gece, vec3(0.4199999868869781494140625 + (k * 0.100000001490116119384765625))), gece * 0.4199999868869781494140625, vec3(k / 3.2000000476837158203125));
        c = mix(c, t, vec3(g));
        vec2 param_9 = vec2((p.x * 1.7999999523162841796875) - (_167.zaman * (0.02999999932944774627685546875 + (0.00999999977648258209228515625 * k))), (p.y * 3.400000095367431640625) + (k * 4.0));
        float _720 = fbm(param_9);
        float sis = _720;
        c = mix(c, mix(a, ak, vec3(0.1599999964237213134765625)), vec3((smoothstep(0.300000011920928955078125, 0.85000002384185791015625, sis) * smoothstep(0.119999997317790985107421875, 0.75, p.y)) * (0.3400000035762786865234375 - (k * 0.07500000298023223876953125))));
        c += ((((mix(a, ak, vec3(0.4000000059604644775390625)) * hz) * exp((-r) * 2.2000000476837158203125)) * 0.12999999523162841796875) * (1.0 - (k * 0.20000000298023223876953125)));
    }
    for (int i_1 = 0; i_1 < 26; i_1++)
    {
        float k_1 = float(i_1);
        float param_10 = k_1 + 0.4000000059604644775390625;
        float de = h1(param_10);
        float param_11 = k_1 + 2.0;
        float t_1 = _167.zaman * (0.100000001490116119384765625 + (0.100000001490116119384765625 * h1(param_11)));
        float param_12 = k_1;
        float param_13 = k_1 + 5.0;
        vec2 o = vec2(((h1(param_12) * en) + (0.14000000059604644775390625 * sin((t_1 * 2.2999999523162841796875) + k_1))) + (0.0500000007450580596923828125 * sin((t_1 * 5.099999904632568359375) + (k_1 * 2.0))), (0.1599999964237213134765625 + (0.60000002384185791015625 * h1(param_13))) + (0.070000000298023223876953125 * cos((t_1 * 3.099999904632568359375) + (k_1 * 1.7000000476837158203125))));
        float param_14 = k_1 + 7.0;
        float pr = pow(0.5 + (0.5 * sin((_167.zaman * (0.800000011920928955078125 + (0.89999997615814208984375 * h1(param_14)))) + (k_1 * 2.2999999523162841796875))), 1.7999999523162841796875);
        float d = length(p - o);
        float param_15 = k_1 + 3.0;
        vec3 ren = mix(mix(b, ak, vec3(0.3499999940395355224609375)), mix(a, ak, vec3(0.5)), vec3(step(0.7200000286102294921875, h1(param_15))));
        c += ((ren * pr) * ((0.699999988079071044921875 * exp((-d) * (30.0 - (17.0 * de)))) + (1.2999999523162841796875 * (1.0 - smoothstep(0.0030000000260770320892333984375, 0.007000000216066837310791015625 + (0.006000000052154064178466796875 * de), d)))));
    }
    return c;
}

void main()
{
    float en = _167.boyut.x / _167.boyut.y;
    float px = 1.0 / _167.boyut.y;
    vec2 p = vec2(qt_TexCoord0.x * en, qt_TexCoord0.y);
    vec2 param = p;
    float param_1 = en;
    float param_2 = px;
    vec3 c = sahne(param, param_1, param_2);
    c = mix(c, _167.zemin.xyz * 0.800000011920928955078125, vec3((0.62000000476837158203125 * smoothstep(0.62000000476837158203125, 0.100000001490116119384765625, qt_TexCoord0.x)) * smoothstep(0.300000011920928955078125, 0.560000002384185791015625, p.y)));
    c = mix(c, _167.zemin.xyz, vec3((smoothstep(0.5, 0.9700000286102294921875, p.y) * 0.959999978542327880859375) + (step(0.98500001430511474609375, p.y) * 0.039999999105930328369140625)));
    vec2 param_3 = gl_FragCoord.xy;
    c += vec3((h2(param_3) - 0.5) / 160.0);
    vec2 q = vec2((abs(qt_TexCoord0.x - 0.5) * _167.boyut.x) - ((_167.boyut.x * 0.5) - _167.kose), _167.kose - (qt_TexCoord0.y * _167.boyut.y));
    float a = 1.0 - smoothstep(-0.60000002384185791015625, 0.60000002384185791015625, length(max(q, vec2(0.0))) - _167.kose);
    gl_FragData[0] = (vec4(c, 1.0) * a) * _167.qt_Opacity;
}

