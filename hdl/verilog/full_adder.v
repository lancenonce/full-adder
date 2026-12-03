// 1-bit full adder, written gate by gate.
//
// Every internal wire is one physical gate on the board:
//   x1   = a ^ b      -> 74HC86 gate 1
//   s    = x1 ^ cin   -> 74HC86 gate 2
//   a1   = a & b      -> 74HC08 gate 1
//   a2   = cin & x1   -> 74HC08 gate 2
//   cout = a1 | a2    -> 74HC32 gate 1
//
// VHDL twin: ../vhdl/full_adder.vhd
// This is the module a future Tiny Tapeout design would instantiate.

`timescale 1ns / 1ps
`default_nettype none

module full_adder (            // VHDL: entity full_adder is port (...)
    input  wire a, b, cin,     // VHDL: a, b, cin : in  std_logic
    output wire s, cout        // VHDL: s, cout   : out std_logic
);
    wire x1, a1, a2;           // VHDL: signal x1, a1, a2 : std_logic;

    assign x1   = a ^ b;       // VHDL: x1 <= a xor b;
    assign s    = x1 ^ cin;
    assign a1   = a & b;       // VHDL: a1 <= a and b;
    assign a2   = cin & x1;
    assign cout = a1 | a2;     // VHDL: cout <= a1 or a2;
endmodule

`default_nettype wire
