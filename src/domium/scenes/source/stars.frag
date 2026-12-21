// The 'stars' scene of Domium's cover, as GLSL 1.20 taken out of stars.qsb (the gallery's compiled shader;
// its uniforms keep their first names). To change a scene, edit this and compile it again with Qt's qsb tool:
//   qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o stars.qsb stars.frag   (after turning it back into Vulkan-style GLSL 440)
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

uniform buf _243;

varying vec2 qt_TexCoord0;

mat2 don(float a)
{
    float c = cos(a);
    float s = sin(a);
    return mat2(vec2(c, -s), vec2(s, c));
}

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

float sat(float x)
{
    return clamp(x, 0.0, 1.0);
}

float h1(float n)
{
    return fract(sin(n * 127.09999847412109375) * 43758.546875);
}

float sirt(float x, float t)
{
    vec2 param = vec2(x, t);
    vec2 param_1 = vec2(x * 2.2999999523162841796875, t + 5.0);
    vec2 param_2 = vec2(x * 5.099999904632568359375, t + 9.0);
    vec2 param_3 = vec2(x * 11.0, t + 3.0);
    return (((gur(param) * 0.550000011920928955078125) + (gur(param_1) * 0.2800000011920928955078125)) + (gur(param_2) * 0.119999997317790985107421875)) + (gur(param_3) * 0.0500000007450580596923828125);
}

vec3 sahne(vec2 p, float en, float px)
{
    vec3 gece = _243.zemin.xyz;
    vec3 a = _243.vurgu.xyz;
    vec3 b = _243.vurgu2.xyz;
    vec3 ak = _243.metin.xyz;
    vec3 c = mix(gece * 0.550000011920928955078125, mix(gece, a, vec3(0.3400000035762786865234375)), vec3(smoothstep(0.0, 0.800000011920928955078125, p.y)));
    float param = -0.5;
    vec2 q = don(param) * (p - vec2(en * 0.5, 0.3499999940395355224609375));
    float kol = exp(((-q.y) * q.y) * 16.0);
    vec2 param_1 = (q * 3.400000095367431640625) + vec2(_243.zaman * 0.006000000052154064178466796875, 0.0);
    float _440 = fbm(param_1);
    float toz = _440;
    vec2 param_2 = (q * 2.0) + vec2(4.0);
    float _450 = fbm(param_2);
    c += (((mix(a, b, vec3(smoothstep(0.3499999940395355224609375, 0.64999997615814208984375, _450))) * kol) * smoothstep(0.25, 0.800000011920928955078125, toz)) * 0.550000011920928955078125);
    vec2 param_3 = (q * 5.5) + vec2(9.0);
    float _472 = fbm(param_3);
    c *= (1.0 - ((kol * 0.3499999940395355224609375) * smoothstep(0.5, 0.7200000286102294921875, _472)));
    for (int i = 0; i < 3; i++)
    {
        float k = float(i);
        float ol = 13.0 + (k * 11.0);
        vec2 s = ((p * ol) + vec2((_243.zaman * 0.00999999977648258209228515625) * (3.0 - k), 0.0)) + vec2(k * 37.0);
        vec2 n = floor(s);
        vec2 f = fract(s) - vec2(0.5);
        vec2 param_4 = n + vec2(k * 5.0);
        float r = h2(param_4);
        if (r > 0.519999980926513671875)
        {
            vec2 param_5 = n + vec2(3.099999904632568359375);
            vec2 param_6 = n + vec2(7.69999980926513671875);
            vec2 o = (vec2(h2(param_5), h2(param_6)) - vec2(0.5)) * 0.699999988079071044921875;
            float d = length(f - o) / ol;
            vec2 param_7 = n + vec2(1.39999997615814208984375);
            float bo = ((0.00120000005699694156646728515625 + (0.00260000000707805156707763671875 * pow(h2(param_7), 5.0))) * (1.0 - (k * 0.1500000059604644775390625))) + (px * 0.300000011920928955078125);
            vec2 param_8 = n + vec2(2.0);
            float par = 0.550000011920928955078125 + (0.449999988079071044921875 * sin((_243.zaman * (1.2000000476837158203125 + (3.0 * h2(param_8)))) + (r * 60.0)));
            vec2 param_9 = n + vec2(9.0);
            vec2 param_10 = n + vec2(6.0);
            vec3 ren = mix(ak, mix(a, b, vec3(step(0.5, h2(param_9)))), vec3(0.3499999940395355224609375 * h2(param_10)));
            c += (((ren * (1.0 - smoothstep(bo * 0.5, bo * 1.60000002384185791015625, d))) * par) * (0.949999988079071044921875 - (k * 0.20000000298023223876953125)));
            c += ((((ren * step(0.920000016689300537109375, r)) * 0.2199999988079071044921875) * par) * exp((-d) * 110.0));
        }
    }
    float kt = 0.0;
    vec3 kr = vec3(0.0);
    for (int i_1 = 0; i_1 < 3; i_1++)
    {
        float k_1 = float(i_1);
        float y0 = ((0.5 - (k_1 * 0.070000000298023223876953125)) + (0.100000001490116119384765625 * sin(((p.x * (1.7000000476837158203125 + (k_1 * 0.60000002384185791015625))) + (_243.zaman * 0.1599999964237213134765625)) + (k_1 * 2.0)))) + (0.0500000007450580596923828125 * sin(((p.x * 4.30000019073486328125) - (_243.zaman * 0.2199999988079071044921875)) + k_1));
        float u = y0 - p.y;
        vec2 param_11 = vec2(((p.x * (16.0 + (k_1 * 6.0))) + (_243.zaman * 0.5)) + (3.0 * sin((_243.zaman * 0.100000001490116119384765625) + (p.x * 2.0))), k_1 * 9.0);
        float per = 0.449999988079071044921875 + (0.550000011920928955078125 * gur(param_11));
        vec2 param_12 = vec2((p.x * 1.60000002384185791015625) - (_243.zaman * 0.119999997317790985107421875), k_1 * 4.0);
        float g = ((smoothstep(-0.014999999664723873138427734375, 0.0199999995529651641845703125, u) * exp((-max(u, 0.0)) * (6.5 + (k_1 * 1.5)))) * per) * (0.449999988079071044921875 + (0.550000011920928955078125 * gur(param_12)));
        float param_13 = (u * 4.0) + (k_1 * 0.1500000059604644775390625);
        kr += ((mix(a, b, vec3(sat(param_13))) * g) * (0.85000002384185791015625 - (k_1 * 0.180000007152557373046875)));
    }
    c += kr;
    float t = _243.zaman / 5.5;
    float n_1 = floor(t);
    float f_1 = fract(t) * 6.0;
    if (f_1 < 1.0)
    {
        float param_14 = n_1 + 1.0;
        float param_15 = n_1 + 2.0;
        vec2 o_1 = vec2(en * (0.25 + (0.550000011920928955078125 * h1(param_14))), 0.039999999105930328369140625 + (0.1599999964237213134765625 * h1(param_15)));
        float param_16 = n_1;
        vec2 y = normalize(vec2((h1(param_16) > 0.5) ? 1.0 : (-1.0), 0.4199999868869781494140625));
        vec2 v = (p - o_1) - ((y * f_1) * 0.75);
        float u_1 = dot(v, -y);
        float l = abs(dot(v, vec2(-y.y, y.x)));
        c += (((((mix(ak, a, vec3(0.20000000298023223876953125)) * step(0.0, u_1)) * exp((-u_1) * 9.0)) * (1.0 - smoothstep(0.0, 0.006000000052154064178466796875, l))) * sin(f_1 * 3.141590118408203125)) * 1.2999999523162841796875);
    }
    for (int i_2 = 0; i_2 < 2; i_2++)
    {
        float k_2 = float(i_2);
        float param_17 = ((p.x * (1.2999999523162841796875 + k_2)) + 4.0) + (k_2 * 9.0);
        float param_18 = 2.0 + (k_2 * 3.0);
        float y_1 = (0.800000011920928955078125 - (k_2 * 0.02999999932944774627685546875)) - ((0.23999999463558197021484375 - (k_2 * 0.119999997317790985107421875)) * sirt(param_17, param_18));
        if (i_2 == 1)
        {
            float x = p.x * 26.0;
            float m = floor(x);
            float cx = fract(x) - 0.5;
            float param_19 = m;
            y_1 -= max(0.0, ((0.054999999701976776123046875 + (0.07500000298023223876953125 * h1(param_19))) * (1.0 - (abs(cx) * 2.2000000476837158203125))) * (0.86000001430511474609375 + (0.14000000059604644775390625 * fract(p.y * 60.0))));
        }
        c = mix(c, mix(mix(gece, a, vec3(0.300000011920928955078125)), gece * 0.449999988079071044921875, vec3(k_2)), vec3(smoothstep(-px, px, p.y - y_1)));
    }
    return c;
}

void main()
{
    float en = _243.boyut.x / _243.boyut.y;
    float px = 1.0 / _243.boyut.y;
    vec2 p = vec2(qt_TexCoord0.x * en, qt_TexCoord0.y);
    vec2 param = p;
    float param_1 = en;
    float param_2 = px;
    vec3 c = sahne(param, param_1, param_2);
    c = mix(c, _243.zemin.xyz * 0.800000011920928955078125, vec3((0.62000000476837158203125 * smoothstep(0.62000000476837158203125, 0.100000001490116119384765625, qt_TexCoord0.x)) * smoothstep(0.300000011920928955078125, 0.560000002384185791015625, p.y)));
    c = mix(c, _243.zemin.xyz, vec3((smoothstep(0.5, 0.9700000286102294921875, p.y) * 0.959999978542327880859375) + (step(0.98500001430511474609375, p.y) * 0.039999999105930328369140625)));
    vec2 param_3 = gl_FragCoord.xy;
    c += vec3((h2(param_3) - 0.5) / 160.0);
    vec2 q = vec2((abs(qt_TexCoord0.x - 0.5) * _243.boyut.x) - ((_243.boyut.x * 0.5) - _243.kose), _243.kose - (qt_TexCoord0.y * _243.boyut.y));
    float a = 1.0 - smoothstep(-0.60000002384185791015625, 0.60000002384185791015625, length(max(q, vec2(0.0))) - _243.kose);
    gl_FragData[0] = (vec4(c, 1.0) * a) * _243.qt_Opacity;
}

