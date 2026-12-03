-- Exhaustive testbench: drives all 8 input combinations and checks
-- {cout, s} against the arithmetic sum a + b + cin.

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity full_adder_tb is
end entity full_adder_tb;

architecture sim of full_adder_tb is
  signal a, b, cin, s, cout : std_logic := '0';
begin
  dut : entity work.full_adder
    port map (a => a, b => b, cin => cin, s => s, cout => cout);

  stimulus : process
    variable v        : unsigned(2 downto 0);
    variable expected : natural;
    variable got      : natural;
    variable errors   : natural := 0;
  begin
    for i in 0 to 7 loop
      v   := to_unsigned(i, 3);
      a   <= v(2);
      b   <= v(1);
      cin <= v(0);
      wait for 10 ns;

      expected := to_integer(v(2 downto 2)) + to_integer(v(1 downto 1))
                + to_integer(v(0 downto 0));
      got := 2 * to_integer(unsigned'('0' & cout)) + to_integer(unsigned'('0' & s));

      if got /= expected then
        errors := errors + 1;
        report "FAIL a=" & std_logic'image(a) & " b=" & std_logic'image(b)
             & " cin=" & std_logic'image(cin)
             & " expected=" & integer'image(expected)
             & " got=" & integer'image(got)
          severity error;
      end if;
    end loop;

    if errors = 0 then
      report "PASS: all 8 cases" severity note;
    else
      report integer'image(errors) & " case(s) failed" severity failure;
    end if;
    wait;  -- stop the simulation
  end process stimulus;
end architecture sim;
