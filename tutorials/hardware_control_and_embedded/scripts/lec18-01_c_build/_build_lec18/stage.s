	.file	"build_stage.c"
	.text
	.globl	initialized
	.data
	.align 4
	.type	initialized, @object
	.size	initialized, 4
initialized:
	.long	100
	.globl	uninitialized
	.bss
	.align 4
	.type	uninitialized, @object
	.size	uninitialized, 4
uninitialized:
	.zero	4
	.globl	limit
	.section	.rodata
	.align 4
	.type	limit, @object
	.size	limit, 4
limit:
	.long	32
	.type	tag, @object
	.size	tag, 4
tag:
	.string	"L18"
	.text
	.globl	square
	.type	square, @function
square:
.LFB0:
	.cfi_startproc
	endbr64
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register 6
	movl	%edi, -4(%rbp)
	movl	-4(%rbp), %eax
	imull	%eax, %eax
	popq	%rbp
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE0:
	.size	square, .-square
	.section	.rodata
	.align 8
.LC0:
	.string	"%s init=%d zero=%d limit=%d square=%d\n"
	.text
	.globl	main
	.type	main, @function
main:
.LFB1:
	.cfi_startproc
	endbr64
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register 6
	movl	uninitialized(%rip), %eax
	addl	$1, %eax
	movl	%eax, uninitialized(%rip)
	movl	$7, %edi
	call	square
	movl	%eax, %ecx
	movl	$32, %r8d
	movl	uninitialized(%rip), %edx
	movl	initialized(%rip), %eax
	leaq	tag(%rip), %rsi
	leaq	.LC0(%rip), %rdi
	movl	%ecx, %r9d
	movl	%edx, %ecx
	movl	%eax, %edx
	movl	$0, %eax
	call	printf@PLT
	movl	$0, %eax
	popq	%rbp
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE1:
	.size	main, .-main
	.ident	"GCC: (Ubuntu 15.2.0-16ubuntu1) 15.2.0"
	.section	.note.GNU-stack,"",@progbits
	.section	.note.gnu.property,"a"
	.align 8
	.long	1f - 0f
	.long	4f - 1f
	.long	5
0:
	.string	"GNU"
1:
	.align 8
	.long	0xc0000002
	.long	3f - 2f
2:
	.long	0x3
3:
	.align 8
4:
