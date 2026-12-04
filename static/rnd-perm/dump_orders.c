/* Print the block order of IOR's old LFSR (-z -z -z before hpc/ior#589) and
   of the bit-mixer permutation, one block per line.
   Usage: dump_orders lfsr|perm N SEED
   Build: see gen_figs.py (needs both versions of IOR's utilities-rand.c). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
void * u_lfsr_range_init(uint64_t, uint64_t);
uint64_t u_lfsr_range_step(void *);
void * u_perm_range_init(uint64_t, uint64_t);
uint64_t u_perm_range_step(void *);
uint64_t u_perm_range_at(void *, uint64_t);
int main(int argc, char ** argv){
  uint64_t n = strtoull(argv[2], 0, 10), seed = strtoull(argv[3], 0, 10);
  int lfsr = !strcmp(argv[1], "lfsr");
  void * r = lfsr ? u_lfsr_range_init(n, seed) : u_perm_range_init(n, seed);
  for (uint64_t i = 0; i < n; i++)
    printf("%llu\n", (unsigned long long)(lfsr ? u_lfsr_range_step(r) : u_perm_range_step(r)));
  return 0;
}
