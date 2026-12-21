// The 'sunset' scene of Domium's cover, as GLSL 1.20 taken out of sunset.qsb (the gallery's compiled shader;
// its uniforms keep their first names). To change a scene, edit this and compile it again with Qt's qsb tool:
//   qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o sunset.qsb sunset.frag   (after turning it back into Vulkan-style GLSL 440)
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

uniform buf _221;

varying vec2 qt_TexCoord0;

float sat(float x)
{
    return clamp(x, 0.0, 1.0);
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

vec3 gok(vec2 p, float en, float px)
{
    vec3 gece = _221.zemin.xyz;
    vec3 a = _221.vurgu.xyz;
    vec3 b = _221.vurgu2.xyz;
    vec3 ak = _221.metin.xyz;
    float uf = 0.519999980926513671875;
    vec2 g = p - vec2(en * 0.63999998569488525390625, uf - 0.07500000298023223876953125);
    float r = length(g);
    float param = p.y / uf;
    vec3 c = mix(mix(gece, a, vec3(0.4199999868869781494140625)), mix(b, ak, vec3(0.2199999988079071044921875)), vec3(pow(sat(param), 1.5)));
    c += (mix(b, ak, vec3(0.5)) * ((0.4000000059604644775390625 * exp((-r) * 4.0)) + (0.1599999964237213134765625 * exp((-r) * 1.5))));
    float gu = 1.0 - smoothstep(0.16500000655651092529296875 - px, 0.16500000655651092529296875 + px, r);
    c = mix(c, mix(mix(b, ak, vec3(0.800000011920928955078125)), vec3(1.0), vec3(0.3499999940395355224609375 * (1.0 - smoothstep(0.0, 0.17000000178813934326171875, r)))), vec3(gu));
    for (int i = 0; i < 3; i++)
    {
        float k = float(i);
        vec2 param_1 = vec2(((p.x * (1.2000000476837158203125 + (k * 0.5))) - (_221.zaman * (0.01200000010430812835693359375 + (0.00999999977648258209228515625 * k)))) + (k * 9.0), (p.y * (8.0 + (k * 3.0))) + (k * 5.0));
        float _498 = fbm(param_1);
        float n = _498;
        float m = (smoothstep(0.5, 0.7400000095367431640625, n) * smoothstep(0.0199999995529651641845703125, 0.1599999964237213134765625, p.y)) * smoothstep(uf + 0.0199999995529651641845703125, uf - 0.100000001490116119384765625, p.y);
        c = mix(c, mix(mix(a, b, vec3(0.3499999940395355224609375 + (k * 0.25))), ak, vec3(0.14000000059604644775390625 + (0.550000011920928955078125 * exp((-r) * 4.5)))), vec3(m * (0.550000011920928955078125 - (k * 0.07999999821186065673828125))));
    }
    return c;
}

float sirt(float x, float t)
{
    vec2 param = vec2(x, t);
    vec2 param_1 = vec2(x * 2.2999999523162841796875, t + 5.0);
    vec2 param_2 = vec2(x * 5.099999904632568359375, t + 9.0);
    vec2 param_3 = vec2(x * 11.0, t + 3.0);
    return (((gur(param) * 0.550000011920928955078125) + (gur(param_1) * 0.2800000011920928955078125)) + (gur(param_2) * 0.119999997317790985107421875)) + (gur(param_3) * 0.0500000007450580596923828125);
}

float kus(inout vec2 q, float ka)
{
    q.x = abs(q.x);
    return 1.0 - smoothstep(0.00120000005699694156646728515625, 0.0035999999381601810455322265625, abs(q.y - ((((-(0.3499999940395355224609375 + ka)) * q.x) + (((26.0 * ka) * q.x) * q.x)) + 0.0)) + step(0.01899999938905239105224609375, q.x));
}

vec3 sahne(vec2 p, float en, float px)
{
    vec3 gece = _221.zemin.xyz;
    vec3 a = _221.vurgu.xyz;
    vec3 b = _221.vurgu2.xyz;
    vec3 ak = _221.metin.xyz;
    float uf = 0.519999980926513671875;
    float gx = en * 0.63999998569488525390625;
    vec3 c;
    if (p.y < uf)
    {
        vec2 param = p;
        float param_1 = en;
        float param_2 = px;
        c = gok(param, param_1, param_2);
        float param_3 = (p.x * 2.599999904632568359375) + 1.0;
        float param_4 = 8.0;
        float ad = (uf + 0.01200000010430812835693359375) - ((0.085000000894069671630859375 * sirt(param_3, param_4)) * smoothstep(0.62000000476837158203125, 0.1500000059604644775390625, p.x / en));
        c = mix(c, mix(mix(a, b, vec3(0.4000000059604644775390625)), gece, vec3(0.5)), vec3(smoothstep(-px, px, p.y - ad)));
        for (int i = 0; i < 4; i++)
        {
            float k = float(i);
            vec2 o = vec2(mod((0.449999988079071044921875 + (k * 0.07500000298023223876953125)) + (_221.zaman * 0.02199999988079071044921875), en + 0.20000000298023223876953125) - 0.100000001490116119384765625, (0.17000000178813934326171875 + (0.0350000001490116119384765625 * abs(k - 1.5))) + (0.00999999977648258209228515625 * sin((_221.zaman * 0.699999988079071044921875) + k)));
            vec2 param_5 = p - o;
            float param_6 = 0.3499999940395355224609375 * sin((_221.zaman * 4.5) + (k * 1.2999999523162841796875));
            float _718 = kus(param_5, param_6);
            c = mix(c, gece, vec3(0.75 * _718));
        }
    }
    else
    {
        float d = p.y - uf;
        float z = 0.0500000007450580596923828125 / (d + 0.01200000010430812835693359375);
        vec2 w = vec2(((p.x - gx) * z) * 5.0, z * 11.0);
        vec2 param_7 = w + vec2(_221.zaman * 0.180000007152557373046875, _221.zaman * 0.85000002384185791015625);
        float _758 = fbm(param_7);
        float n1 = _758;
        vec2 param_8 = ((w * 1.89999997615814208984375) + vec2((-_221.zaman) * 0.2800000011920928955078125, _221.zaman * 1.10000002384185791015625)) + vec2(4.0);
        float _776 = fbm(param_8);
        float n2 = _776;
        float dal = (n1 * 0.60000002384185791015625) + (n2 * 0.4000000059604644775390625);
        c = mix(mix(b, mix(a, ak, vec3(0.180000007152557373046875)), vec3(0.449999988079071044921875)), mix(gece, a, vec3(0.36000001430511474609375)), vec3(smoothstep(0.0, 0.300000011920928955078125, d)));
        vec2 param_9 = vec2(p.x + ((dal - 0.5) * 0.14000000059604644775390625), (uf - (d * 0.89999997615814208984375)) - 0.00999999977648258209228515625);
        float param_10 = en;
        float param_11 = 0.0199999995529651641845703125;
        c = mix(c, gok(param_9, param_10, param_11), vec3(0.4199999868869781494140625 * (1.0 - smoothstep(0.0, 0.3499999940395355224609375, d))));
        c *= (0.7400000095367431640625 + (0.60000002384185791015625 * dal));
        float yol = exp(-pow((p.x - gx) / (0.100000001490116119384765625 + (d * 0.949999988079071044921875)), 2.0));
        c += (((mix(b, ak, vec3(0.7200000286102294921875)) * yol) * smoothstep(0.519999980926513671875, 0.660000026226043701171875, dal)) * (1.0499999523162841796875 - (1.2000000476837158203125 * d)));
        c += ((mix(b, ak, vec3(0.5)) * yol) * 0.1599999964237213134765625);
        c += (((ak * smoothstep(0.660000026226043701171875, 0.7400000095367431640625, n2)) * 0.1599999964237213134765625) * smoothstep(0.0199999995529651641845703125, 0.1500000059604644775390625, d));
        c += ((mix(b, ak, vec3(0.60000002384185791015625)) * 0.300000011920928955078125) * exp((-d) * 90.0));
    }
    return c;
}

void main()
{
    float en = _221.boyut.x / _221.boyut.y;
    float px = 1.0 / _221.boyut.y;
    vec2 p = vec2(qt_TexCoord0.x * en, qt_TexCoord0.y);
    vec2 param = p;
    float param_1 = en;
    float param_2 = px;
    vec3 c = sahne(param, param_1, param_2);
    c = mix(c, _221.zemin.xyz * 0.800000011920928955078125, vec3((0.62000000476837158203125 * smoothstep(0.62000000476837158203125, 0.100000001490116119384765625, qt_TexCoord0.x)) * smoothstep(0.300000011920928955078125, 0.560000002384185791015625, p.y)));
    c = mix(c, _221.zemin.xyz, vec3((smoothstep(0.5, 0.9700000286102294921875, p.y) * 0.959999978542327880859375) + (step(0.98500001430511474609375, p.y) * 0.039999999105930328369140625)));
    vec2 param_3 = gl_FragCoord.xy;
    c += vec3((h2(param_3) - 0.5) / 160.0);
    vec2 q = vec2((abs(qt_TexCoord0.x - 0.5) * _221.boyut.x) - ((_221.boyut.x * 0.5) - _221.kose), _221.kose - (qt_TexCoord0.y * _221.boyut.y));
    float a = 1.0 - smoothstep(-0.60000002384185791015625, 0.60000002384185791015625, length(max(q, vec2(0.0))) - _221.kose);
    gl_FragData[0] = (vec4(c, 1.0) * a) * _221.qt_Opacity;
}

