; 8088raw.asm
;
; Perform a cycle test to see how closely we match to the cycle timings
; of an 8088 on a real IBM 5150, taking into account DRAM refresh.
;
cpu	8086
org	00h
        
main:

        push     ds
        mov      ax, 0000h
        mov      ds, ax
        mov      ax, 8CFAh
        mov      [0000h], ax ; Set up first AAA
        pop      ds
        
        mov      ax, 0ABh
        mov      ss, ax
        mov      ax, 0FFFEh      ; set up stack pointer to 0AAA:FFFE (first push writes to 10aa6)
        mov      sp, ax
        jmp      begin_test
        
begin_test:

        mov     ax, 07000h
        mov     ds, ax
        mov     es, ax

        mov     al, 54h         ; Timer 1, LSB, Mode 2
        out     43h, al         ; Timer 8253-5 (AT: 8254.2).
        mov     al, 12h         ; Timer 1 = 18
        out     41h, al         ; Timer 8253-5 (AT: 8254.2).

        mov     ax, 1234h
        xor     bx, bx
        mov     cx, bx
        mov     dx, 5678h
        mov     si, bx
        mov     di, bx
        add     ax, 1234h
        add     dx, 1234h
        add     al, 12h
        add     dl, 12h
        add     [12D6h], ax
        add     [12D6h], dx
        add     ax, [12D6h]
        add     dx, [12D6h]
        add     ax, dx
        add     dx, ax
        add     al, dl
        add     dl, al
        push    es
        pop     es
        or      ax, 1234h
        or      dx, 1234h
        or      al, 12h
        or      dl, 12h
        or      [12D6h], ax
        or      [12D6h], dx
        or      ax, [12D6h]
        or      dx, [12D6h]
        or      ax, dx
        or      dx, ax
        or      al, dl
        or      dl, al
        push    cs
        pop     es
        adc     ax, 1234h
        adc     dx, 1234h
        adc     al, 12h
        adc     dl, 12h
        adc     [12D6h], ax
        adc     [12D6h], dx
        adc     ax, [12D6h]
        adc     dx, [12D6h]
        adc     ax, dx
        adc     dx, ax
        adc     al, dl
        adc     dl, al
        push    ax
        mov     ax, sp
        push    ss
        pop     ss
        mov     sp, ax
        pop     ax
        sbb     ax, 1234h
        sbb     dx, 1234h
        sbb     al, 12h
        sbb     dl, 12h
        sbb     [12D6h], ax
        sbb     [12D6h], dx
        sbb     ax, [12D6h]
        sbb     dx, [12D6h]
        sbb     ax, dx
        sbb     dx, ax
        sbb     al, dl
        sbb     dl, al
        push    ds
        pop     ds
        and     ax, 1234h
        and     dx, 1234h
        and     al, 12h
        and     dl, 12h
        and     [12D6h], ax
        and     [12D6h], dx
        and     ax, [12D6h]
        and     dx, [12D6h]
        and     ax, dx
        and     dx, ax
        and     al, dl
        and     dl, al
        mov     ax, es:[bx]
        daa
        sub     ax, 1234h
        sub     dx, 1234h
        sub     al, 12h
        sub     dl, 12h
        sub     [12D6h], ax
        sub     [12D6h], dx
        sub     ax, [12D6h]
        sub     dx, [12D6h]
        sub     ax, dx
        sub     dx, ax
        sub     al, dl
        sub     dl, al
        mov     ax, cs:[bx]
        das
        xor     ax, 1234h
        xor     dx, 1234h
        xor     al, 12h
        xor     dl, 12h
        xor     [12D6h], ax
        xor     [12D6h], dx
        xor     ax, [12D6h]
        xor     dx, [12D6h]
        xor     ax, dx
        xor     dx, ax
        xor     al, dl
        xor     dl, al
        mov     ax, ss:[bx]
        aaa
        cmp     ax, 1234h
        cmp     dx, 1234h
        cmp     al, 12h
        cmp     dl, 12h
        cmp     [12D6h], ax
        cmp     [12D6h], dx
        cmp     ax, [12D6h]
        cmp     dx, [12D6h]
        cmp     ax, dx
        cmp     dx, ax
        cmp     al, dl
        cmp     dl, al
        db      3Eh
        lodsw
        aas
        inc     ax
        inc     cx
        inc     dx
        inc     bx
        inc     si
        inc     di
        dec     ax
        dec     cx
        dec     dx
        dec     bx
        dec     si
        dec     di
        push    ax
        push    cx
        push    dx
        push    bx
        push    bp
        push    si
        push    di
        pop     di
        pop     si
        pop     bp
        pop     bx
        pop     dx
        pop     cx
        pop     ax
        xor     cx, cx
        dec     cx
        stc
        jb      short _test_jump_01
        nop

_test_jump_01:
        clc
        jb      short _test_jump_01
        inc     cx
        jcxz    _test_jump_01
        sub     cx, 2
        jmp     short _test_jump_03

_test_jump_02:
        inc     cx
        clc

_test_jump_03:
        jbe     short _test_jump_02
        mov     cx, 2

_test_loop01:
        nop
        loop    _test_loop01
        test    ax, 1234h
        test    dx, 1234h
        test    al, 12h
        test    dl, 12h
        test    [12D6h], ax
        test    [12D6h], dx
        test    [12D6h], ax
        test    [12D6h], dx
        test    ax, dx
        test    dx, ax
        test    al, dl
        test    dl, al
        lea     ax, [12D6h]
        mov     es, word [bx+si+1234h]
        nop
        xchg    ax, [12D6h]
        xchg    dx, [12D6h]
        xchg    ax, [12D6h]
        xchg    dx, [12D6h]
        xchg    ax, dx
        xchg    ax, dx
        xchg    dl, al
        xchg    al, dl
        cbw
        push    ds
        pop     es
        mov     di, si
        movsb
        movsw
        movsb
        movsw
        lodsb
        stosb
        lodsw
        stosw
        lodsb
        stosb
        lodsw
        stosw
        cmpsb
        cmpsw
        cmpsb
        cmpsw
        scasb
        scasw
        scasb
        scasw
        mov     al, 12h
        mov     cl, 12h
        mov     dl, 12h
        mov     bl, 12h
        mov     ah, 12h
        mov     ch, 12h
        mov     dh, 12h
        mov     bh, 12h
        mov     ax, 1234h
        mov     cx, 1234h
        mov     dx, 1234h
        mov     bx, 1234h
        mov     si, 1234h
        mov     di, 1234h
        les     bx, [1234h]
        mov     bx, 0FFFFh
        rol     bl, 1
        rol     byte [12DCh], 1
        ror     bl, 1
        ror     byte [12DCh], 1
        rcl     bl, 1
        rcl     byte [12DCh], 1
        rcr     bl, 1
        rcr     byte [12DCh], 1
        shl     bl, 1
        shl     byte [12DCh], 1
        shr     bl, 1
        shr     byte [12DCh], 1
        shl     bl, 1
        shl     byte [12DCh], 1
        sar     bl, 1
        sar     byte [12DCh], 1
        rol     bx, 1
        rol     word [12D6h], 1
        ror     bx, 1
        ror     word [12D6h], 1
        rcl     bx, 1
        rcl     word [12D6h], 1
        rcr     bx, 1
        rcr     word [12D6h], 1
        shl     bx, 1
        shl     word [12D6h], 1
        shr     bx, 1
        shr     word [12D6h], 1
        shl     bx, 1
        shl     word [12D6h], 1
        sar     bx, 1
        sar     word [12D6h], 1
        mov     cl, 4
        rol     bl, cl
        rol     byte [12DCh], cl
        ror     bl, cl
        ror     byte [12DCh], cl
        rcl     bl, cl
        rcl     byte [12DCh], cl
        rcr     bl, cl
        rcr     byte [12DCh], cl
        shl     bl, cl
        shl     byte [12DCh], cl
        shr     bl, cl
        shr     byte [12DCh], cl
        shl     bl, cl
        shl     byte [12DCh], cl
        sar     bl, cl
        sar     byte [12DCh], cl
        rol     bx, cl
        rol     word [12D6h], cl
        ror     bx, cl
        ror     word [12D6h], cl
        rcl     bx, cl
        rcl     word [12D6h], cl
        rcr     bx, cl
        rcr     word [12D6h], cl
        shl     bx, cl
        shl     word [12D6h], cl
        shr     bx, cl
        shr     word [12D6h], cl
        shl     bx, cl
        shl     word [12D6h], cl
        sar     bx, cl
        sar     word [12D6h], cl
        aad
        nop
        nop
        nop
        nop
        nop
        nop
        aam
        nop
        nop
        nop
        nop
        nop
        nop
        xlatb
        mov     ax, 1234h
        mov     dx, 5678h
        cmc
        not     dl
        not     ax
        neg     dl
        neg     ax
        mov     dx, 20BDh
        mul     dx
        mov     bx, 2710h
        div     bx
        nop
        nop
        nop
        nop
        nop
        nop
        imul    dx
        nop
        nop
        nop
        nop
        nop
        nop
        idiv    bx
        clc
        stc
        pushf
        cld
        std
        popf
        mov     ax, 1234h
        mov     dx, 1234h
        mov     al, 12h
        mov     dl, 12h
        mov     [12D6h], ax
        mov     [12D6h], dx
        mov     ax, [12D6h]
        mov     dx, [12D6h]
        mov     ax, dx
        mov     dx, ax
        mov     al, dl
        mov     dl, al
        mov     dx, cs:[bx]
        mov     dx, [bp+0]
        mov     dx, es:[si]
        mov     dx, [di]
        lea     bx, [0Ah]
        push    word [bx]
        pop     word [bx]
        ret