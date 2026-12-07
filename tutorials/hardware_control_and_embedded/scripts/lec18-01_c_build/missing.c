// 第18讲：未定义引用实验。声明并调用了从未定义的函数。
extern int not_defined_anywhere(int x);

int main(void)
{
    return not_defined_anywhere(1);
}
