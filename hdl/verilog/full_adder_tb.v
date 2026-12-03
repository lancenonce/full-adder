// Exhaustive testbench: drives all 8 input combinations and checks
// {cout, s} against the arithmetic sum a + b + cin.

`timescale 1ns / 1ps

module full_adder_tb;
    reg  a, b, cin;
    wire s, cout;
    integer i;
    integer errors = 0;
    integer expected;

    full_adder dut (.a(a), .b(b), .cin(cin), .s(s), .cout(cout));

    initial begin
        $dumpfile("full_adder.vcd");
        $dumpvars(0, full_adder_tb);

        for (i = 0; i < 8; i = i + 1) begin
            {a, b, cin} = i[2:0];
            #10;
            expected = a + b + cin;   // integer context: no 1-bit truncation
            if ({cout, s} !== expected[1:0]) begin
                errors = errors + 1;
                $display("FAIL a=%b b=%b cin=%b expected=%0d got=%b%b",
                         a, b, cin, expected, cout, s);
            end
        end

        if (errors == 0) $display("PASS: all 8 cases");
        else             $fatal(1, "%0d case(s) failed", errors);
        $finish;
    end
endmodule
