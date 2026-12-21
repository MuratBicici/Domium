// The 'rain' scene of Domium's cover, as GLSL 1.20 taken out of rain.qsb (the gallery's compiled shader;
// its uniforms keep their first names). To change a scene, edit this and compile it again with Qt's qsb tool:
//   qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o rain.qsb rain.frag   (after turning it back into Vulkan-style GLSL 440)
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

uniform buf _172;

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

float h1(float n)
{
    return fract(sin(n * 127.09999847412109375) * 43758.546875);
}

vec3 sehir(vec2 p, float px)
{
    vec3 gece = _172.zemin.xyz;
    vec3 a = _172.vurgu.xyz;
    vec3 b = _172.vurgu2.xyz;
    vec3 c = mix(gece * 0.800000011920928955078125, mix(gece, mix(a, b, vec3(0.550000011920928955078125)), vec3(0.519999980926513671875)), vec3(smoothstep(-0.100000001490116119384765625, 0.62000000476837158203125, p.y)));
    vec2 param = vec2((p.x * 1.60000002384185791015625) - (_172.zaman * 0.02999999932944774627685546875), p.y * 3.0);
    float _357 = fbm(param);
    c += ((mix(a, b, vec3(0.60000002384185791015625)) * 0.100000001490116119384765625) * smoothstep(0.4000000059604644775390625, 0.89999997615814208984375, _357));
    for (int i = 0; i < 3; i++)
    {
        float k = float(i);
        float gen = 0.085000000894069671630859375 + (k * 0.04500000178813934326171875);
        float kx = ((p.x + (k * 0.37000000476837158203125)) + 2.0) / gen;
        float n = floor(kx);
        float fx = fract(kx);
        float param_1 = (n * 1.7000000476837158203125) + (k * 31.0);
        float boy = 0.62000000476837158203125 - ((0.2199999988079071044921875 + (0.2599999904632568359375 * h1(param_1))) * (1.0 - (k * 0.2199999988079071044921875)));
        float param_2 = n + (k * 7.0);
        float cat = (step(0.60000002384185791015625, h1(param_2)) * step(abs(fx - 0.5), 0.2199999988079071044921875)) * 0.0350000001490116119384765625;
        float ust = boy - cat;
        float param_3 = (n * 2.2999999523162841796875) + k;
        float anten = (step(0.7200000286102294921875, h1(param_3)) * (1.0 - smoothstep(0.00999999977648258209228515625, 0.00999999977648258209228515625 + (px / gen), abs(fx - 0.5)))) * step(ust - 0.070000000298023223876953125, p.y);
        float var = max(smoothstep(-px, px, p.y - ust), anten);
        vec3 duvar = mix(mix(gece, mix(a, b, vec3(0.5)), vec3(0.36000001430511474609375 - (k * 0.12999999523162841796875))), gece * 0.550000011920928955078125, vec3(k * 0.36000001430511474609375));
        duvar *= (0.819999992847442626953125 + (0.300000011920928955078125 * smoothstep(1.0, 0.0, fx)));
        vec2 w = vec2(fx * (4.0 + k), (p.y - ust) / (0.026000000536441802978515625 + (k * 0.006000000052154064178466796875)));
        vec2 wi = floor(w);
        vec2 wf = fract(w);
        vec2 param_4 = wi + vec2((n * 13.0) + (k * 51.0), n * 3.0);
        float yan = h2(param_4);
        float acik = (step(0.60000002384185791015625, yan) * step(0.5, wi.y)) * step((wi.y * (0.026000000536441802978515625 + (k * 0.006000000052154064178466796875))) + ust, 0.63999998569488525390625);
        acik *= (1.0 - (step(0.98500001430511474609375, yan) * step(0.5, fract((_172.zaman * 0.3499999940395355224609375) + (yan * 90.0)))));
        float cam = ((smoothstep(0.1599999964237213134765625, 0.23999999463558197021484375, wf.x) * smoothstep(0.839999973773956298828125, 0.7599999904632568359375, wf.x)) * smoothstep(0.2199999988079071044921875, 0.319999992847442626953125, wf.y)) * smoothstep(0.800000011920928955078125, 0.699999988079071044921875, wf.y);
        vec3 isik = mix(mix(b, _172.metin.xyz, vec3(0.449999988079071044921875)), mix(a, _172.metin.xyz, vec3(0.25)), vec3(step(0.5, fract(yan * 37.0))));
        duvar = mix(duvar, isik, vec3((cam * acik) * (0.4199999868869781494140625 + (0.2199999988079071044921875 * k))));
        float param_5 = (n * 5.099999904632568359375) + (k * 3.0);
        float ne = step(0.699999988079071044921875, h1(param_5)) * step(0.5, k);
        float nx = abs(fx - 0.839999973773956298828125);
        float ny = smoothstep(0.02999999932944774627685546875, 0.039999999105930328369140625, p.y - ust) * smoothstep(0.23999999463558197021484375, 0.23000000417232513427734375, p.y - ust);
        float param_6 = n;
        float param_7 = n + 4.0;
        float tit = 0.819999992847442626953125 + (0.180000007152557373046875 * step(0.07999999821186065673828125, fract((_172.zaman * (0.4000000059604644775390625 + h1(param_6))) + h1(param_7))));
        float param_8 = n + 9.0;
        vec3 nr = mix(a, b, vec3(step(0.5, h1(param_8))));
        duvar += ((((nr * ne) * ny) * tit) * ((0.89999997615814208984375 * (1.0 - smoothstep(0.0350000001490116119384765625, 0.0599999986588954925537109375, nx))) + (0.449999988079071044921875 * exp((-nx) * 13.0))));
        float kir = anten * (1.0 - smoothstep(0.0, 0.00999999977648258209228515625, abs((p.y - ust) + 0.06599999964237213134765625)));
        duvar += (((b * kir) * (0.5 + (0.5 * sin((_172.zaman * 2.5) + n)))) * 2.0);
        c = mix(c, duvar, vec3(var));
        c += ((mix(a, b, vec3(0.5)) * 0.0350000001490116119384765625) * smoothstep(0.300000011920928955078125, 0.62000000476837158203125, p.y));
    }
    return c;
}

vec3 sahne(vec2 p, float en, float px)
{
    float su = 0.63999998569488525390625;
    vec3 c;
    if (p.y < su)
    {
        vec2 param = p;
        float param_1 = px;
        c = sehir(param, param_1);
    }
    else
    {
        float d = p.y - su;
        vec2 param_2 = vec2(p.x * 9.0, (d * 60.0) - (_172.zaman * 1.39999997615814208984375));
        float dal = ((gur(param_2) - 0.5) * 0.0500000007450580596923828125) * smoothstep(0.0, 0.100000001490116119384765625, d);
        float hal = 0.0;
        for (int i = 0; i < 9; i++)
        {
            float k = float(i);
            float t = (_172.zaman * 0.89999997615814208984375) + (k * 0.37000000476837158203125);
            float n = floor(t);
            float param_3 = k + (n * 3.099999904632568359375);
            float param_4 = (k * 2.0) + n;
            vec2 o = vec2(h1(param_3) * en, (su + 0.02999999932944774627685546875) + (h1(param_4) * 0.300000011920928955078125));
            float r = length((p - o) * vec2(1.0, 3.2000000476837158203125));
            float y = fract(t) * 0.1599999964237213134765625;
            hal += ((1.0 - smoothstep(0.0, 0.01200000010430812835693359375, abs(r - y))) * (1.0 - fract(t)));
        }
        vec2 param_5 = vec2((p.x + dal) + (hal * 0.0199999995529651641845703125), su - (d * 1.25));
        float param_6 = px;
        c = ((sehir(param_5, param_6) * 0.7200000286102294921875) + (_172.zemin.xyz * 0.100000001490116119384765625)) + ((_172.vurgu.xyz * hal) * 0.2199999988079071044921875);
    }
    float ya = 0.0;
    for (int i_1 = 0; i_1 < 4; i_1++)
    {
        float k_1 = float(i_1);
        float ol = 34.0 - (k_1 * 7.0);
        vec2 q = vec2(p.x + (p.y * 0.100000001490116119384765625), p.y) * vec2(ol, 1.89999997615814208984375 - (k_1 * 0.25));
        float s = floor(q.x);
        float param_7 = s + (k_1 * 9.0);
        float param_8 = (s * 3.2999999523162841796875) + k_1;
        q.y -= ((_172.zaman * ((2.599999904632568359375 + (k_1 * 0.699999988079071044921875)) + (h1(param_7) * 1.2000000476837158203125))) + (h1(param_8) * 9.0));
        vec2 param_9 = vec2(s, floor(q.y)) + vec2(k_1 * 17.0);
        float v = step(0.449999988079071044921875, h2(param_9));
        float f = fract(q.y);
        float x = abs(fract(q.x) - 0.5);
        ya += ((((v * smoothstep(0.800000011920928955078125, 0.980000019073486328125, f)) * (1.0 - smoothstep(0.9700000286102294921875, 1.0, f))) * (1.0 - smoothstep(0.0199999995529651641845703125 + (0.014999999664723873138427734375 * k_1), 0.070000000298023223876953125 + (0.0199999995529651641845703125 * k_1), x))) * (0.1599999964237213134765625 + (k_1 * 0.070000000298023223876953125)));
    }
    return c + (mix(_172.vurgu.xyz, _172.metin.xyz, vec3(0.60000002384185791015625)) * ya);
}

void main()
{
    float en = _172.boyut.x / _172.boyut.y;
    float px = 1.0 / _172.boyut.y;
    vec2 p = vec2(qt_TexCoord0.x * en, qt_TexCoord0.y);
    vec2 param = p;
    float param_1 = en;
    float param_2 = px;
    vec3 c = sahne(param, param_1, param_2);
    c = mix(c, _172.zemin.xyz * 0.800000011920928955078125, vec3((0.62000000476837158203125 * smoothstep(0.62000000476837158203125, 0.100000001490116119384765625, qt_TexCoord0.x)) * smoothstep(0.300000011920928955078125, 0.560000002384185791015625, p.y)));
    c = mix(c, _172.zemin.xyz, vec3((smoothstep(0.5, 0.9700000286102294921875, p.y) * 0.959999978542327880859375) + (step(0.98500001430511474609375, p.y) * 0.039999999105930328369140625)));
    vec2 param_3 = gl_FragCoord.xy;
    c += vec3((h2(param_3) - 0.5) / 160.0);
    vec2 q = vec2((abs(qt_TexCoord0.x - 0.5) * _172.boyut.x) - ((_172.boyut.x * 0.5) - _172.kose), _172.kose - (qt_TexCoord0.y * _172.boyut.y));
    float a = 1.0 - smoothstep(-0.60000002384185791015625, 0.60000002384185791015625, length(max(q, vec2(0.0))) - _172.kose);
    gl_FragData[0] = (vec4(c, 1.0) * a) * _172.qt_Opacity;
}

