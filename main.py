from decimal import Decimal, getcontext

def velocities(m_a: Decimal, v_a: Decimal, m_b: Decimal, v_b: Decimal, external_forces: Decimal = Decimal('0')):
    denom = m_a + m_b
    va_prime = (m_a - m_b) / denom * v_a + (Decimal(2) * m_b) / denom * v_b
    vb_prime = (Decimal(2) * m_a) / denom * v_a + (m_b - m_a) / denom * v_b

    va_prime = va_prime + external_forces
    vb_prime = vb_prime + external_forces
    return va_prime, vb_prime

def simulate(m1: Decimal, m2: Decimal, v0: Decimal,
             x1_init: Decimal = Decimal('1.0'),
             x2_init: Decimal = Decimal('5.0'),
             time_tolerance: Decimal = Decimal('1e-30'),
             max_collisions: int = 1000000,
             external_forces: Decimal = Decimal('0')):

    x1 = Decimal(x1_init)
    x2 = Decimal(x2_init)
    v1 = Decimal('0')
    v2 = -Decimal(v0)

    inf = Decimal('1e40')

    collisions = 0
    iterations = 0


    while iterations < max_collisions:
        iterations += 1

        # Время до столкновения m1 со стеной (если v1 < 0)
        if v1 < 0:
            t_wall = x1 / (-v1)
            if t_wall <= 0:
                t_wall = inf
        else:
            t_wall = inf

        # Время до столкновения m2 и m1 (если x2 > x1 и v2 < v1)
        if x2 > x1 and v2 < v1:
            denom = (v1 - v2)
            # отвалидируем деление на ноль (хотя условие v2 < v1 исключает ноль)
            if denom == 0:
                t_mass = inf
            else:
                t_mass = (x2 - x1) / denom
                if t_mass <= 0:
                    t_mass = inf
        else:
            t_mass = inf

        # Если больше не будет столкновений, то завершаем
        if t_wall == inf and t_mass == inf:
            break

        #Выбираем ближайшее событие, если они почти одновременны, то будет действовать соглашение: сначала столкновение масс, потом - стена
        if abs(t_wall - t_mass) <= time_tolerance:
            t_next = t_mass
            event = 'mass_then_maybe_wall'
        else:
            if t_mass < t_wall:
                t_next = t_mass
                event = 'mass'
            else:
                t_next = t_wall
                event = 'wall'

        # переносимся во время t_next
        x1 = x1 + v1 * t_next
        x2 = x2 + v2 * t_next

        # Обработка ивента
        if event in ('mass', 'mass_then_maybe_wall'):
            v1, v2 = velocities(m1, v1, m2, v2, external_forces=external_forces)
            collisions += 1

            if event == 'mass_then_maybe_wall':
                if x1 <= time_tolerance:
                    x1 = Decimal('0')
                    v1 = -v1
                    collisions += 1

        elif event == 'wall':
            if x1 <= time_tolerance:
                x1 = Decimal('0')
            v1 = -v1
            collisions += 1

        # предотвратим ошибки в расчетах
        if x1 < 0:
            x1 = Decimal('0')

    else:
        # предел итераций
        raise RuntimeError(f"Превышено max_collisions ({max_collisions}). Видимо, реальное число столкновений чрезвычайно велико")

    return collisions

def main():
    # значения по умолчанию
    m1 = Decimal('1.0')
    v0 = Decimal('1.0')
    n_values = [1, 2, 3, 4, 5, 6]

    max_n = max(n_values) if len(n_values) > 0 else 1
    suggested_prec = max(60, max_n * 10 + 30)
    getcontext().prec = suggested_prec

    time_tolerance = Decimal('1e-30')

    # заголовок
    print("n, m1, m2, v0, N")

    for n in n_values:
        m2 = m1 * (Decimal(10) ** Decimal(n))
        try:
            N = simulate(m1=m1, m2=m2, v0=v0,
                         x1_init=Decimal('1.0'), x2_init=Decimal('5.0'),
                         time_tolerance=time_tolerance,
                         max_collisions=10000000,
                         external_forces=Decimal('1'))
        except RuntimeError as e:
            N = f"ERROR: {e}"
        # ans
        print(f"{n}, {format(m1, 'f')}, {format(m2, 'f')}, {format(v0, 'f')}, {N}")
main()