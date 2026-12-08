def sine_expression(count: int, prefix: str) -> str:
    terms = [f"{prefix}{i}*sin({i + 1}*pi*t/T)" for i in range(count)]
    return " + ".join(terms)


# expected result -> "charge0 + charge1*sin(2*pi*t/T) + charge2*cos(2*pi*t/T) + charge3*sin(4*pi*t/T)"
def fourier_expression(count: int, prefix: str) -> str:
    def get_f_term(idx):
        if idx == 0:
            return f"{prefix}{idx}"
        elif idx % 2 == 1:
            return f"{prefix}{idx}*sin({(2 * ((idx+1) // 2))}*pi*t/T)"
        else:
            return f"{prefix}{idx}*cos({(2 * ((idx+1) // 2))}*pi*t/T)"



    terms = [get_f_term(idx) for idx in range(count)]

    return " + ".join(terms)

if __name__ == "__main__":
    print(sine_expression(count = 5, prefix = "flux"))
    print(fourier_expression(count = 6, prefix = "charge"))
