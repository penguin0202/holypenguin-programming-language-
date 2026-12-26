	.def	@feat.00;
	.scl	3;
	.type	0;
	.endef
	.globl	@feat.00
@feat.00 = 0
	.file	"<string>"
	.def	main;
	.scl	2;
	.type	32;
	.endef
	.text
	.globl	main
	.p2align	4
main:
.seh_proc main
	pushq	%rbp
	.seh_pushreg %rbp
	subq	$48, %rsp
	.seh_stackalloc 48
	leaq	48(%rsp), %rbp
	.seh_setframe %rbp, 48
	.seh_endprologue
	callq	__main
	movl	$0, -12(%rbp)
	movb	$0, -5(%rbp)
	movl	$0, -12(%rbp)
	movb	$1, -5(%rbp)
	testb	$1, -5(%rbp)
	jne	.LBB0_1
	jmp	.LBB0_2
.LBB0_1:
	movl	$0, -4(%rbp)
	movl	$10, -4(%rbp)
	jmp	.LBB0_3
.LBB0_2:
	xorl	%eax, %eax
	subl	$1, %eax
	movl	%eax, -12(%rbp)
.LBB0_3:
	jmp	.LBB0_4
.LBB0_4:
	cmpl	$4, -12(%rbp)
	jge	.LBB0_6
	movl	-12(%rbp), %eax
	addl	$1, %eax
	movl	%eax, -12(%rbp)
	cmpl	$2, -12(%rbp)
	je	.LBB0_7
	jmp	.LBB0_8
.LBB0_6:
	movl	-12(%rbp), %edx
	leaq	.L.print_fmt(%rip), %rcx
	callq	printf
	jmp	.LBB0_11
.LBB0_7:
	jmp	.LBB0_4
.LBB0_8:
	cmpl	$3, -12(%rbp)
	jne	.LBB0_10
	jmp	.LBB0_6
.LBB0_10:
	jmp	.LBB0_4
.LBB0_11:
	callq	getchar
	movl	%eax, %ecx
	cmpl	$10, %ecx
	sete	%al
	cmpl	$-1, %ecx
	sete	%cl
	orb	%cl, %al
	testb	$1, %al
	jne	.LBB0_12
	jmp	.LBB0_11
.LBB0_12:
	leaq	.L.pause_fmt(%rip), %rcx
	callq	printf
	callq	getchar
	xorl	%eax, %eax
		addq	$48, %rsp
	popq	%rbp
		retq
	.seh_endproc

	.section	.rdata,"dr"
.L.print_fmt:
	.asciz	"%d\n"

.L.input_fmt:
	.asciz	"%d"

	.p2align	4, 0x0
.L.pause_fmt:
	.asciz	"Press Enter key to continue . . ."

