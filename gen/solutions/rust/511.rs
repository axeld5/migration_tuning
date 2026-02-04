pub fn find_Min_Sum(num: i32) -> i32 {
    let mut sum = 0;
    let mut n = num;
    let mut i = 2;
    while i * i <= n {
        while n % i == 0 {
            sum += i;
            n /= i;
        }
        i += 1;
    }
    sum += n;
    sum
}
