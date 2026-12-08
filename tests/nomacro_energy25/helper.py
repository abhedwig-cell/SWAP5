"""Read/write only declared original B1 workspace in a test visibility image."""
import hashlib,json
H=lambda b:hashlib.sha256(b).hexdigest()
ORDER=['tmpold','thoma','thomb','thomc','thomf','thomx','theave','heacnd']
def source(visibility):
 assert visibility['complete_exact_byte_inverse'] and visibility['changed_bytes']==10
 names={q['prefix']:q['symbol'] for q in visibility['changes']};assert set(names)==set(ORDER+['fair','tsoiltb'])
 declarations='\n'.join('extern double v_'+name+'[] __asm__("'+names[name]+'");' for name in ORDER)
 declarations+='\n'+ '\n'.join('extern unsigned char d_'+name+'[] __asm__("'+names[name]+'");' for name in ('fair','tsoiltb'))
 arrays=','.join('v_'+name for name in ORDER)
 text='''#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
typedef struct {
 void *base; ptrdiff_t offset;
 struct {size_t elem_len; int32_t version; int8_t rank,type; int16_t attribute;} dtype;
 ptrdiff_t span;
 struct {ptrdiff_t stride,lower,upper;} dim;
} desc_t;
_Static_assert(sizeof(desc_t)==64,"Unsupported descriptor ABI");
DECLARATIONS
static void check(int ok){if(!ok){fputs("B1_PRIVATE_OBSERVER_LAYOUT_REFUSED\\n",stderr);abort();}}
static desc_t descriptor(const unsigned char *p){desc_t d;memcpy(&d,p,64);return d;}
static size_t count(desc_t d,size_t maximum){
 if(!d.base)return 0;
 check(d.dtype.elem_len==8&&d.dtype.rank==1&&d.dtype.type==3&&d.span==8);
 check(d.dim.stride==1&&d.dim.lower==1&&d.dim.upper>=1&&(size_t)d.dim.upper<=maximum);
 return (size_t)d.dim.upper;
}
static double **vectors(void){static double *a[]={ARRAYS};return a;}
size_t b1_cache_size(size_t n){check(n>0&&n<=100000);return 8*n*8+128+8*count(descriptor(d_fair),n)+8*count(descriptor(d_tsoiltb),n);}
void b1_cache_read(size_t n,void *output,size_t bytes){
 check(bytes==b1_cache_size(n));unsigned char *p=output;double **a=vectors();
 for(size_t k=0;k<8;k++){memcpy(p,a[k],n*8);p+=n*8;}
 memcpy(p,d_fair,64);p+=64;memcpy(p,d_tsoiltb,64);p+=64;
 desc_t f=descriptor(d_fair),t=descriptor(d_tsoiltb);size_t nf=count(f,n),nt=count(t,n);
 if(nf){memcpy(p,f.base,nf*8);p+=nf*8;}if(nt)memcpy(p,t.base,nt*8);
}
void b1_cache_write(size_t n,const void *input,size_t bytes){
 check(bytes==b1_cache_size(n));const unsigned char *p=input;double **a=vectors();
 const unsigned char *configuration=p+8*n*8;
 /* Heap identities/shapes are configuration, never replaced by a pointer copy. */
 check(!memcmp(configuration,d_fair,64)&&!memcmp(configuration+64,d_tsoiltb,64));
 for(size_t k=0;k<8;k++){memcpy(a[k],p,n*8);p+=n*8;}p+=128;
 desc_t f=descriptor(d_fair),t=descriptor(d_tsoiltb);size_t nf=count(f,n),nt=count(t,n);
 if(nf){memcpy(f.base,p,nf*8);p+=nf*8;}if(nt)memcpy(t.base,p,nt*8);
}
void b1_cache_poison(size_t n,int kind){
 check(kind==1||kind==2);uint64_t bits=UINT64_C(0x7ff8000000000025);double value=7.125e70;
 if(kind==2)memcpy(&value,&bits,8);double **a=vectors();
 for(size_t k=0;k<8;k++)for(size_t i=0;i<n;i++)memcpy(a[k]+i,&value,8);
 desc_t f=descriptor(d_fair);size_t nf=count(f,n);
 for(size_t i=0;i<nf;i++)memcpy((double*)f.base+i,&value,8);
 /* Descriptors and initial-profile table are never poisoned. */
}
'''.replace('DECLARATIONS',declarations).replace('ARRAYS',arrays)
 return text.encode(),dict(role='Test-only original private-workspace observer and controlled poison, never linked into the public application',workspace_order=ORDER,descriptor_bytes=64,configuration_descriptors_never_overwritten=True,initial_profile_table_never_poisoned=True,original_symbols=names,helper_sha256=H(text.encode()))
STUB=b'''#include <stddef.h>
#include <stdlib.h>
size_t b1_cache_size(size_t n){abort();return 0;}
void b1_cache_read(size_t n,void*p,size_t b){abort();}
void b1_cache_write(size_t n,const void*p,size_t b){abort();}
void b1_cache_poison(size_t n,int k){abort();}
'''
