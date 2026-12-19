in vec3 pos,norm;in vec2 st;in vec4 pigment;in vec4 prm;
layout(std430,binding=0) readonly buffer Matrices{mat4 model[];};
out vec3 P,N,skin;
uniform int slot;
flat out int airID;
out vec2 U;
out vec4 color,metal;
void main(){
 int ix=prm.w<0.?slot:int(prm.w+.5);
 mat4 M=model[ix];airID=ix;skin=pos;
 P=(M*vec4(pos,1.)).xyz;N=mat3(M)*norm;U=st;color=pigment;metal=prm;
 gl_Position=VP*vec4(P,1.);
}
