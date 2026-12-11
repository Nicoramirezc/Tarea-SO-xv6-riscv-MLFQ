#include "types.h"
#include "param.h"
#include "memlayout.h"
#include "riscv.h"
#include "spinlock.h"
#include "proc.h"
#include "defs.h"

#ifdef SCHEDULER_MLFQ
#define POLICY_NAME "MLFQ"
#else
#define POLICY_NAME "RR"
#endif

char *
qname(int level)
{
  if (level == 0)
    return "Q0";
  if (level == 1)
    return "Q1";
  if (level == 2)
    return "Q2";
  return "NA";
}

void
trace_ev(struct proc *p, char *event, char *from, char *to, int used,
         char *reason)
{
#if TRACE_ON
  printk("tick=%u policy=%s pid=%d event=%s from=%s to=%s used=", ticks,
         POLICY_NAME, p->pid, event, from, to);
  if (used < 0)
    printk("NA");
  else
    printk("%d", used);
  printk(" reason=%s\n", reason);
#else
  (void)p;
  (void)event;
  (void)from;
  (void)to;
  (void)used;
  (void)reason;
#endif
}

void
trace_created(struct proc *p, char *reason)
{
#ifdef SCHEDULER_MLFQ
  trace_ev(p, "CREATED", "NA", qname(p->qlevel), p->qused, reason);
#else
  trace_ev(p, "CREATED", "NA", "NA", -1, reason);
#endif
}

void
trace_exit(struct proc *p)
{
#ifdef SCHEDULER_MLFQ
  trace_ev(p, "EXIT", qname(p->qlevel), "NONE", p->qused, "EXIT");
#else
  trace_ev(p, "EXIT", "NA", "NA", -1, "EXIT");
#endif
}

// Measurement summary: always printed, with TRACE=0 or TRACE=1.
void
trace_summary(struct proc *p)
{
  printk("medicion policy=%s pid=%d name=%s t_creacion=%u t_terminacion=%u "
         "tiempo_sistema=%u\n",
         POLICY_NAME, p->pid, p->name, p->t_creation, p->t_termination,
         p->t_termination - p->t_creation);
}
