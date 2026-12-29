import re,sys
# Separate accounting build only. Preserve the red zone, flags and all GPRs.
print('.comm fft_shuffle_count,8,8\n.hidden fft_shuffle_count')
if sys.argv[1]=='reflect16':
 print('.text\n.globl fft_counts\n.type fft_counts,@function\nfft_counts:\n leaq fft_shuffle_count(%rip),%rax\n ret\n.size fft_counts,.-fft_counts')
for l in sys.stdin:
 if re.match(r'^\s+v?(?:shuf|pshuf|perm|unpck|punpck|blend|pblend|insert|extract|movdup|movddup|movshdup|movsldup)\w*\s',l):
  print(' leaq -128(%rsp),%rsp\n pushfq\n incq fft_shuffle_count(%rip)\n popfq\n leaq 128(%rsp),%rsp')
 print(l,end='')
