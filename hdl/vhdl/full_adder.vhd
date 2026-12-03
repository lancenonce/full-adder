-- 1-bit full adder, written gate by gate.
--
-- Every internal signal is one physical gate on the board:
--   x1   = a xor b      -> 74HC86 gate 1
--   s    = x1 xor cin   -> 74HC86 gate 2
--   a1   = a and b      -> 74HC08 gate 1
--   a2   = cin and x1   -> 74HC08 gate 2
--   cout = a1 or a2     -> 74HC32 gate 1
--
-- Verilog twin: ../verilog/full_adder.v

library ieee;
use ieee.std_logic_1164.all;

entity full_adder is              -- Verilog: module full_adder (...);
  port (
    a, b, cin : in  std_logic;    -- Verilog: input  wire a, b, cin
    s, cout   : out std_logic     -- Verilog: output wire s, cout
  );
end entity full_adder;

architecture gates of full_adder is
  signal x1, a1, a2 : std_logic;  -- Verilog: wire x1, a1, a2;
begin
  x1   <= a xor b;                -- Verilog: assign x1 = a ^ b;
  s    <= x1 xor cin;
  a1   <= a and b;                -- Verilog: assign a1 = a & b;
  a2   <= cin and x1;
  cout <= a1 or a2;               -- Verilog: assign cout = a1 | a2;
end architecture gates;
