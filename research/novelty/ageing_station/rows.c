/* Single-pass reducer for Latin-1 TUM text rows after header verification.
   Called via ctypes. No allocation or file access. See extract.py for schema. */
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef struct {
    double t, step, q;
    long id,line,state;
    char cmd[64];
} Row;

typedef void (*notify)(long,const Row*,const Row*,double);

static int parse_real(char *field,double *value) {
    char *end;
    *value=strtod(field,&end);
    return (end!=field && *end==0 && isfinite(*value));
}
static int parse_int(char *field,long *value) {
    char *end;
    *value=strtol(field,&end,10);
    return (end!=field && *end==0);
}

/* Counters indexed as in extract.py, one line buffer per call. */
int reduce_rows(char *buf,Row *prev,long *s,notify event) {
    char *str=buf;
    while (*str) {
        char *f[17];
        for(int k=0;k<17;k++){
            char *ptr=strchr(str,k==16?'\n':'\t');
            if (!ptr) return 1;
            f[k]=str;
            *ptr=0;
            if (ptr>str && ptr[-1]=='\r') ptr[-1]=0;
            str=ptr+1;
        }
        Row row={0};
        if (!parse_real(f[0],&row.t)||!parse_int(f[1],&row.id)||!parse_real(f[2],&row.step)
            ||!parse_int(f[3],&row.line)||!parse_real(f[10],&row.q)||!parse_int(f[16],&row.state)
            ||strlen(f[4])>=sizeof(row.cmd)) return 2;
        strcpy(row.cmd,f[4]);
        if(s[0]++) {
            int same=(prev->line==row.line && !strcmp(row.cmd,prev->cmd));
            int dir=(!strcmp(row.cmd,"Charge")?1:(!strcmp(row.cmd,"Discharge")?-1:0));
            int pair=(prev->state==1 && row.state==4);
            double back=same?dir*(prev->q-row.q)*1000.:0.;
            int flags[12]={same, same && dir, row.t<prev->t, row.t==prev->t,
                same && row.step<prev->step, row.id==prev->id, row.id<prev->id,
                row.id>prev->id+1, pair, back>1., row.state==4,
                same && fabs((row.t-prev->t)-(row.step-prev->step))*3600>1.};
            int hit=0;
            for(int k=0;k<12;k++) {
                s[k+1]+=flags[k];
                if(k>=2 && k!=3 && flags[k])hit=1;
            }
            if(hit)event(s[0],prev,&row,back);
        }
        *prev=row;
    }
    return 0;
}
