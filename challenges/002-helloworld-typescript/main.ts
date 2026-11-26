type CaseVariants<S extends string> = S extends `${infer Character}${infer Rest}`
  ? Lowercase<Character> extends Uppercase<Character>
    ? `${Character}${CaseVariants<Rest>}`
    : `${Lowercase<Character>}${CaseVariants<Rest>}`
      | `${Uppercase<Character>}${CaseVariants<Rest>}`
  : "";

type HelloWorld = CaseVariants<"Hello, world!">;

function printGreeting(message: HelloWorld): void {
  console.log(message);
}

printGreeting("Hello, world!");
printGreeting("hello, world!");
printGreeting("heLLO, wORld!");
// printGreeting("Hello, TypeScript!"); // 型エラー
